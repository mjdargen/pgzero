import math
import numbers
import os
import types
from collections.abc import Mapping, Sequence

import pygame
import xml.etree.ElementTree as ET

from . import clock, loaders
from .actor import Actor, _set_angle, _set_flip, _set_opacity, _set_scale, rotate_vector
from .animation import TWEEN_FUNCTIONS
from .spellcheck import suggest

FLIP_H = 0x80000000
FLIP_V = 0x40000000
FLIP_D = 0x20000000
GID_MASK = 0x0FFFFFFF

_NO_PROPERTIES = types.MappingProxyType({})


# A square tile's image can face 8 ways. Tiled saves which one with three
# flips, applied the way Actor applies them: flip_d first, then flip_h and
# flip_v. Turning the map a quarter turn makes each tile face another of the
# 8 ways, so the map's angle and the tile's own flips combine into one set of
# flips, and turned tiles are drawn and collide exactly like flipped ones.


def _turn(x, y, angle):
    """Turn the point (x, y) about (0, 0) by angle degrees, counterclockwise
    on the screen like Actor.angle. angle is a multiple of 90, so swapping
    and negating gives the exact answer, with no rounding from sin and cos."""
    for _ in range(int(angle) // 90 % 4):
        x, y = y, -x
    return x, y


def _flip_matrix(flip_h, flip_v, flip_d):
    """Where the flips move a point (x, y) of a tile's image, as (a, b, c, d)
    meaning it goes to (a*x + b*y, c*x + d*y)."""
    a, b, c, d = 1, 0, 0, 1
    if flip_d:  # swap x and y
        a, b, c, d = c, d, a, b
    if flip_h:
        a, b = -a, -b
    if flip_v:
        c, d = -c, -d
    return a, b, c, d


_FLIPS_FOR_MATRIX = {
    _flip_matrix(flip_h, flip_v, flip_d): (flip_h, flip_v, flip_d)
    for flip_h in (False, True)
    for flip_v in (False, True)
    for flip_d in (False, True)
}


def _combine_flips(angle, flip_h, flip_v, flip_d):
    """The flips that show a tile with these flips on a map turned by angle."""
    a, b, c, d = _flip_matrix(flip_h, flip_v, flip_d)
    # Turn where the flips sent the x and y directions.
    a, c = _turn(a, c, angle)
    b, d = _turn(b, d, angle)
    return _FLIPS_FOR_MATRIX[(a, b, c, d)]


def _set_tile_flip(tile, current_surface):
    """Like Actor's flip step, but every tile of the same kind, size and
    flips shares one flipped image, so turning a big map doesn't make a copy
    of the image for every tile."""
    if not (tile._flip_h or tile._flip_v or tile._flip_d):
        return current_surface
    if current_surface is not tile._orig_surf:
        # Changed by an earlier step, like opacity, so it can't be shared.
        return _set_flip(tile, current_surface)
    key = tile._surface_key + (tile._flip_h, tile._flip_v, tile._flip_d)
    surfaces = tile._tileset.setdefault("surfaces", {})
    if key not in surfaces:
        surfaces[key] = _set_flip(tile, current_surface)
    return surfaces[key]


def _get_tile_surface(tileset, tile_col, tile_row, width, height):
    """Return the tile's image at the given size.

    Every tile of the same kind and size shares one image, so that a big map
    doesn't keep thousands of copies of the same grass tile.
    """
    surfaces = tileset.setdefault("surfaces", {})
    key = (tile_col, tile_row, width, height)
    if key not in surfaces:
        tx = tileset["margin"] + tile_col * (tileset["tile_width"] + tileset["spacing"])
        ty = tileset["margin"] + tile_row * (tileset["tile_height"] + tileset["spacing"])

        tile_rect = (tx, ty, tileset["tile_width"], tileset["tile_height"])
        tile_surface = tileset["image"].subsurface(tile_rect)

        surfaces[key] = pygame.transform.scale(tile_surface, (width, height))
    return surfaces[key]


def _scaled_size(length, scale):
    """The length of a tile in whole pixels after scaling.

    The map's grid and its tile images both use this, so that tiles meet
    exactly. With a scale like 0.7, an exact grid of 11.2 pixels and images
    of 11 would leave a gap of one pixel every few tiles.
    """
    return max(1, round(length * scale))


def _check_scale(scale):
    if isinstance(scale, bool) or not isinstance(scale, numbers.Real):
        raise TypeError(f"scale should be a number, like 2 or 1.5, not {scale!r}.")
    if scale <= 0:
        raise ValueError(f"scale should be bigger than 0, like 2 or 0.5, not {scale!r}.")


def _check_col_row(col, row):
    """Return col and row as ints, or explain what they should be."""
    for name, value in (("col", col), ("row", row)):
        if isinstance(value, bool) or not isinstance(value, numbers.Integral):
            raise TypeError(
                f"{name} should be a whole number, like 3, not {value!r}. "
                "To find the col and row at a position in pixels, use "
                "level.pos_to_map(x, y)."
            )
    return int(col), int(row)


def _check_tile_col_row(tile_col, tile_row):
    """Return tile_col and tile_row as ints, or explain what they should be."""
    for name, value in (("tile_col", tile_col), ("tile_row", tile_row)):
        if isinstance(value, bool) or not isinstance(value, numbers.Integral):
            raise TypeError(
                f"{name} should be a whole number, like 3, not {value!r}. It is the "
                "column or row of the image in the tileset, counting from 0."
            )
    return int(tile_col), int(tile_row)


def _check_number(name, value):
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise TypeError(
            f"{name} should be a number, not {value!r}. For a position like "
            "pos, split it into x and y first: x, y = pos"
        )


def _read_only(name, advice):
    """A property that can be read but not assigned, with a helpful error."""
    private = "_" + name

    def get(self):
        return getattr(self, private)

    def set(self, value):
        raise AttributeError(f"A tile's {name} can't be changed directly. {advice}")

    return property(get, set)


_MOVE_ADVICE = "To move a tile, put it in another square with layer.set_tile(col, row, tile)."
_IMAGE_ADVICE = "To show another image from the tileset, use tile.set_tile_image(tile_col, tile_row)."


class Tile(Actor):
    """One tile of a tile map. Each tile is an Actor, so it can be drawn,
    animated and checked for collisions like any other actor.

    Its square on the map and its image in the tileset can be read but not
    assigned, because the layer keeps track of where each tile is.
    """

    map_col = _read_only("map_col", _MOVE_ADVICE)
    map_row = _read_only("map_row", _MOVE_ADVICE)
    tile_col = _read_only("tile_col", _IMAGE_ADVICE)
    tile_row = _read_only("tile_row", _IMAGE_ADVICE)
    tile_id = _read_only("tile_id", _IMAGE_ADVICE)
    tile_gid = _read_only("tile_gid", _IMAGE_ADVICE)
    tileset_firstgid = _read_only("tileset_firstgid", _IMAGE_ADVICE)

    # Flipped tiles share their flipped images (see _set_tile_flip).
    function_order = [_set_opacity, _set_scale, _set_tile_flip, _set_angle]

    def __init__(
        self,
        tileset,
        tileset_firstgid,
        tile_col,
        tile_row,
        map_col,
        map_row,
        map_tile_width,
        map_tile_height,
        scale=1.0,
        flip_h=False,
        flip_v=False,
        flip_d=False,
        layer=None,
        map_angle=0,
    ):
        self._tileset = tileset
        self._layer = layer
        self._tileset_firstgid = tileset_firstgid
        self._map_tile_width = map_tile_width
        self._map_tile_height = map_tile_height
        self._map_scale = max(0.0, scale)
        # The flips set in Tiled, which flip_h, flip_v and flip_d show. The
        # tile is drawn with these combined with the map's angle.
        self._tiled_flip_h = bool(flip_h)
        self._tiled_flip_v = bool(flip_v)
        self._tiled_flip_d = bool(flip_d)
        self._map_angle = map_angle

        super().__init__(self._tile_surface(tile_col, tile_row))

        # Changing the flips redoes the tile's position and image, so skip it
        # for the many tiles that have none.
        if flip_h or flip_v or flip_d or map_angle:
            self._orient()

        self._place(map_col, map_row)

    def __repr__(self):
        return "<Tile map_col={} map_row={} tile_col={} tile_row={}>".format(
            self.map_col, self.map_row, self.tile_col, self.tile_row
        )

    @property
    def scale(self):
        return self._map_scale

    @scale.setter
    def scale(self, scale):
        # Rather than scaling its own copy of its image like other Actors, a
        # tile uses the shared image for its kind of tile at the new size.
        self._map_scale = max(0.0, scale)
        self._set_image(self._tile_surface(self.tile_col, self.tile_row))

    # flip_h, flip_v and flip_d are the flips set in Tiled (or by the game),
    # even after the map has been turned. Actor's own _flip_h, _flip_v and
    # _flip_d hold those combined with the map's angle, which is how the tile
    # is drawn.

    @property
    def flip_h(self):
        return self._tiled_flip_h

    @flip_h.setter
    def flip_h(self, value):
        self._tiled_flip_h = bool(value)
        self._orient()

    @property
    def flip_v(self):
        return self._tiled_flip_v

    @flip_v.setter
    def flip_v(self, value):
        self._tiled_flip_v = bool(value)
        self._orient()

    @property
    def flip_d(self):
        return self._tiled_flip_d

    @flip_d.setter
    def flip_d(self, value):
        self._tiled_flip_d = bool(value)
        self._orient()

    def _orient(self):
        """Draw the tile with its flips combined with the map's angle."""
        self._flip_h, self._flip_v, self._flip_d = _combine_flips(
            self._map_angle, self._tiled_flip_h, self._tiled_flip_v, self._tiled_flip_d
        )
        self._update_pos()
        self._update_transform(_set_tile_flip)

    def _set_map_angle(self, angle):
        """Face the way the tiles of a map turned by angle face."""
        if angle != self._map_angle:
            self._map_angle = angle
            self._orient()

    @property
    def properties(self):
        """The custom properties given to this kind of tile in Tiled."""
        props = self._tileset.get("properties", {}).get(self.tile_id)
        if props is None:
            return _NO_PROPERTIES
        return types.MappingProxyType(props)

    def set_tile_image(self, tile_col, tile_row):
        self.image = self._tile_surface(tile_col, tile_row)

    def _tile_surface(self, tile_col, tile_row):
        """Check (tile_col, tile_row), record the tile ids and return the tile's surface."""
        columns = self._tileset["columns"]
        rows = self._tileset["rows"]
        tile_count = self._tileset["tile_count"]

        if tile_col < 0 or tile_col >= columns:
            raise ValueError(f"tile_col must be between 0 and {columns - 1}")

        if tile_row < 0 or tile_row >= rows:
            raise ValueError(f"tile_row must be between 0 and {rows - 1}")

        tile_id = tile_row * columns + tile_col

        if tile_id >= tile_count:
            raise ValueError(f"tile_col={tile_col}, tile_row={tile_row} points past the tileset's last tile.")

        self._tile_col = tile_col
        self._tile_row = tile_row
        self._tile_id = tile_id
        self._tile_gid = self._tileset_firstgid + tile_id

        # Which shared image this is, for _get_tile_surface and _set_tile_flip.
        self._surface_key = (
            tile_col,
            tile_row,
            _scaled_size(self._map_tile_width, self._map_scale),
            _scaled_size(self._map_tile_height, self._map_scale),
        )
        return _get_tile_surface(self._tileset, *self._surface_key)

    def _place(self, map_col, map_row):
        """Record the tile's square and put it there on the screen."""
        self._map_col = map_col
        self._map_row = map_row

        if self._layer is not None:
            # Use the map's grid, even if this one tile has been scaled.
            self.topleft = self._layer._map._square_topleft(map_col, map_row)
        else:
            width = _scaled_size(self._map_tile_width, self.scale)
            height = _scaled_size(self._map_tile_height, self.scale)
            self.topleft = (width * map_col, height * map_row)

    def copy(self, map_col=None, map_row=None):
        """Return a new tile like this one that isn't in any layer."""
        if map_col is None:
            map_col = self.map_col

        if map_row is None:
            map_row = self.map_row

        return Tile(
            tileset=self._tileset,
            tileset_firstgid=self.tileset_firstgid,
            tile_col=self.tile_col,
            tile_row=self.tile_row,
            map_col=map_col,
            map_row=map_row,
            map_tile_width=self._map_tile_width,
            map_tile_height=self._map_tile_height,
            scale=self.scale,
            flip_h=self.flip_h,
            flip_v=self.flip_v,
            flip_d=self.flip_d,
            map_angle=self._map_angle,
        )


class TileLayer(Sequence):
    """One layer of a tile map.

    A layer works like a list of its tiles, so ``player.collidelist(walls)``,
    ``walls[i]``, ``walls.pop(i)`` and ``for wall in walls`` all work. Each
    square of the map holds at most one tile per layer, which
    ``get_tile(col, row)``, ``set_tile(col, row, tile)`` and
    ``remove_tile(col, row)`` use.
    """

    def __init__(self, tile_map, name, visible=True, groups=()):
        self._map = tile_map
        self._tiles = {}  # (map_col, map_row): Tile, in drawing order
        self._groups = tuple(groups)  # the TileGroups it is in, outermost first
        self.name = name
        self.visible = visible

    def __repr__(self):
        return "<TileLayer {!r} with {} tiles>".format(self.name, len(self._tiles))

    # Working like a list of tiles

    def __len__(self):
        return len(self._tiles)

    def __getitem__(self, index):
        return list(self._tiles.values())[index]

    def __iter__(self):
        # Loop over a copy, so tiles can be removed in the middle of a loop.
        return iter(list(self._tiles.values()))

    def __contains__(self, tile):
        return isinstance(tile, Tile) and tile._layer is self

    def __reversed__(self):
        return reversed(list(self._tiles.values()))

    def index(self, tile, *args):
        return list(self._tiles.values()).index(tile, *args)

    def count(self, tile):
        return 1 if tile in self else 0

    def __add__(self, other):
        return list(self) + list(other)

    def __radd__(self, other):
        return list(other) + list(self)

    def pop(self, index=-1):
        """Remove the tile at index and return it, like list.pop()."""
        if not self._tiles:
            raise IndexError("pop from empty layer {!r}".format(self.name))
        tile = self[index]
        self._take(tile)
        return tile

    def remove(self, tile):
        """Remove tile from the layer, like list.remove()."""
        if tile not in self:
            raise ValueError("{!r} is not in layer {!r}".format(tile, self.name))
        self._take(tile)

    def clear(self):
        """Remove every tile from the layer."""
        for tile in self._tiles.values():
            tile._layer = None
        self._tiles.clear()

    # Squares of the map

    def get_tile(self, col, row):
        """Return the tile in the square at col, row, or None if it is empty."""
        return self._tiles.get(_check_col_row(col, row))

    def set_tile(self, col, row, tile):
        """Put tile in the square at col, row, replacing any tile already
        there. Make the tile with level.create_tile(). Returns the tile."""
        if not isinstance(tile, Tile):
            raise TypeError(
                "set_tile() needs a tile, like "
                "walls.set_tile(col, row, level.create_tile(tile_col, tile_row)), not {!r}".format(tile)
            )
        self._put(tile, col, row)
        return tile

    def remove_tile(self, col, row):
        """Remove the tile in the square at col, row, if there is one.
        Returns the removed tile, or None if the square was empty."""
        tile = self._tiles.get(_check_col_row(col, row))
        if tile is not None:
            self._take(tile)
        return tile

    def _shown(self):
        """Whether the layer is drawn: it, and every group it is in, are visible."""
        return self.visible and all(group.visible for group in self._groups)

    def draw(self):
        """Draw the layer's tiles, unless the layer, or a group it is in, is hidden."""
        if not self._shown():
            return
        from . import game

        if game.screen is None:
            for tile in self._tiles.values():
                tile.draw()
            return

        # A big map has thousands of tiles, most of them off the screen. Skip
        # those here, without calling draw(), using where each tile's image
        # was drawn last time compared to its rect (Actor.draw() saves this).
        # That covers images bigger than the rect, from rotation or a small
        # collision_rect. Tiles not drawn yet, or whose size has changed since,
        # go to Actor.draw(), which works it out again.
        width, height = game.screen.get_size()
        for tile in self._tiles.values():
            offset = tile._draw_offset
            r = tile._rect
            if offset is not None and offset[4] == r.w and offset[5] == r.h:
                x = r.x + offset[0]
                y = r.y + offset[1]
                if x >= width or y >= height or x + offset[2] <= 0 or y + offset[3] <= 0:
                    continue
            tile.draw()

    def _draw_shifted(self, target, dx, dy):
        """Draw the layer onto the surface target, as if every tile were dx,
        dy pixels further right and down. level.draw() uses this while the
        map is turning, to draw parts of the map that are off the screen
        now but come onto it as it turns."""
        if not self._shown():
            return
        width, height = target.get_size()
        blit = target.blit
        for tile in self._tiles.values():
            if not tile.visible:
                continue
            if tile._sprite is not None:
                tile._update_animation()
            r = tile._rect
            offset = tile._draw_offset
            if offset is None or offset[4] != r.w or offset[5] != r.h:
                offset = tile._find_draw_offset()
            x = r.x + offset[0] + dx
            y = r.y + offset[1] + dy
            if x >= width or y >= height or x + offset[2] <= 0 or y + offset[3] <= 0:
                continue
            blit(tile._build_transformed_surf(), (x, y))

    # Bookkeeping

    def _take(self, tile):
        del self._tiles[(tile.map_col, tile.map_row)]
        tile._layer = None

    def _put(self, tile, col, row):
        """Put tile in the square at col, row, replacing what is there."""
        col, row = _check_col_row(col, row)
        self._map._check_on_map(col, row)

        if tile._layer is not None:
            tile._layer._take(tile)
        old_tile = self._tiles.pop((col, row), None)
        if old_tile is not None:
            old_tile._layer = None

        tile._layer = self
        tile._set_map_angle(self._map._angle)
        tile._place(col, row)
        self._tiles[(col, row)] = tile

    def _shift(self, dx, dy):
        # Scrolling moves every tile, so move their rects directly instead of
        # going through Actor.x and Actor.y, which is many times slower.
        for tile in self._tiles.values():
            r = tile._rect
            r.x += dx
            r.y += dy


class TileGroup(Sequence):
    """A group of layers made in Tiled, like a folder in Tiled's Layers list.

    A group works like one list of the tiles in all its layers, including the
    layers in groups inside it, so ``player.collidelist(walls)``,
    ``walls.pop(i)`` and ``for wall in walls`` work just as they do for one
    layer. Each layer is still drawn in its own place in the map, the way
    Tiled draws it.
    """

    def __init__(self, tile_map, name, visible=True):
        self._map = tile_map
        self._layers = []  # every TileLayer inside it, in drawing order
        self.name = name
        self.visible = visible

    def __repr__(self):
        return "<TileGroup {!r} with layers {}>".format(self.name, [layer.name for layer in self._layers])

    @property
    def layers(self):
        """The layers in the group, including those in groups inside it, in
        the order they are drawn."""
        return list(self._layers)

    # Working like one list of the tiles in all its layers

    def _all_tiles(self):
        return [tile for layer in self._layers for tile in layer._tiles.values()]

    def __len__(self):
        return sum(len(layer._tiles) for layer in self._layers)

    def __getitem__(self, index):
        return self._all_tiles()[index]

    def __iter__(self):
        # A copy, so tiles can be removed in the middle of a loop.
        return iter(self._all_tiles())

    def __contains__(self, tile):
        return isinstance(tile, Tile) and any(tile._layer is layer for layer in self._layers)

    def __reversed__(self):
        return reversed(self._all_tiles())

    def index(self, tile, *args):
        return self._all_tiles().index(tile, *args)

    def count(self, tile):
        return 1 if tile in self else 0

    def __add__(self, other):
        return list(self) + list(other)

    def __radd__(self, other):
        return list(other) + list(self)

    def pop(self, index=-1):
        """Remove the tile at index from its layer and return it, like list.pop()."""
        tiles = self._all_tiles()
        if not tiles:
            raise IndexError("pop from empty group {!r}".format(self.name))
        tile = tiles[index]
        tile._layer._take(tile)
        return tile

    def remove(self, tile):
        """Remove tile from its layer, like list.remove()."""
        if tile not in self:
            raise ValueError("{!r} is not in group {!r}".format(tile, self.name))
        tile._layer._take(tile)

    def clear(self):
        """Remove every tile from every layer in the group."""
        for layer in self._layers:
            layer.clear()

    # Squares of the map

    def get_tile(self, col, row):
        """Return the top tile in the square at col, row (the one drawn last,
        from any layer in the group), or None if the square is empty."""
        col, row = _check_col_row(col, row)
        for layer in reversed(self._layers):
            tile = layer._tiles.get((col, row))
            if tile is not None:
                return tile
        return None

    def _which_layer(self, example):
        names = [layer.name for layer in self._layers]
        return (
            "Each layer in a group can have its own tile in a square, so say which "
            "layer, like {}. The layers in group {!r} are: {}".format(
                example.format(repr(names[0] if names else "walls")), self.name, ", ".join(map(repr, names))
            )
        )

    def set_tile(self, col, row, tile):
        raise TypeError(self._which_layer("level[{}].set_tile(col, row, tile)"))

    def remove_tile(self, col, row):
        raise TypeError(
            self._which_layer("level[{}].remove_tile(col, row)")
            + ". To remove the top tile in a square, use "
            "group.remove(group.get_tile(col, row))."
        )

    def draw(self):
        """Draw the group's layers in order, unless the group is hidden."""
        for layer in self._layers:
            layer.draw()


class _Groups(Mapping):
    """level.groups: the map's groups by name, read like a dictionary."""

    def __init__(self, tile_map):
        self._map = tile_map

    def __repr__(self):
        return "<groups of {!r}: {}>".format(self._map._name, list(self._map._groups))

    def __getitem__(self, name):
        groups = self._map._groups
        try:
            return groups[name]
        except KeyError:
            pass
        if groups:
            message = "{!r} has no group named {!r}. Its groups are: {}".format(
                self._map._name, name, ", ".join(map(repr, groups))
            )
        else:
            message = "{!r} has no groups of layers.".format(self._map._name)
        if name in self._map._layers:
            message += " {!r} is a layer, so use level[{!r}].".format(name, name)
        raise KeyError(message)

    def __iter__(self):
        return iter(self._map._groups)

    def __len__(self):
        return len(self._map._groups)


def _check_tween(tween):
    """Return the tween function called tween, as used by animate()."""
    try:
        return TWEEN_FUNCTIONS[tween]
    except (KeyError, TypeError):
        pass
    names = sorted(TWEEN_FUNCTIONS)
    advice = f"tween should be the name of a tween, like 'accel_decel' or 'linear', not {tween!r}."
    if isinstance(tween, str):
        suggestions = suggest(tween, names)
        if suggestions:
            advice += f" Did you mean {suggestions[0]!r}?"
    raise ValueError(advice + " The tweens are: " + ", ".join(names))


class _Turn:
    """A turn that rotate() is showing over duration seconds of the clock.

    The map stays as it was until the turn finishes. Meanwhile draw() shows
    it turned shown degrees around around (an Actor, or an (x, y) that
    scrolls with the map), and each Actor in others is carried that far
    round. For each of those, others holds [actor, where it is on the
    unturned map, where it was last put].
    """

    def __init__(self, angle, around, others, duration, tween, game_clock):
        self.angle = angle
        self.around = around
        self.duration = duration
        self.tween = tween
        self.clock = game_clock
        self.start = game_clock.t
        self.shown = 0
        self.others = [[thing, thing.pos, thing.pos] for thing in others]

    def pivot(self):
        if isinstance(self.around, Actor):
            return self.around.pos
        return self.around


_CHANGE_MAP_ERROR = (
    "A tile map's layers can't be added, removed or replaced. Change the tiles "
    "in a layer instead, e.g. level['walls'].remove_tile(col, row)."
)


class TileMap(Mapping):
    """A map loaded from Tiled. Get a layer by its name, like a dictionary:
    level['walls']. The layers are in the order Tiled draws them. Get a group
    of layers made in Tiled from level.groups, like level.groups['walls'].

    The map can be read like a dictionary, but not changed like one.
    """

    def __init__(self, name, map_tile_width, map_tile_height, scale=1.0, cols=0, rows=0, tilesets=None):
        self._name = name
        self._layers = {}  # name: TileLayer, in drawing order
        self._groups = {}  # name: TileGroup, in the order they are in Tiled
        self._tilesets = tilesets if tilesets is not None else {}
        self._scale = scale
        self._cols = cols
        self._rows = rows
        self._map_tile_width = map_tile_width
        self._map_tile_height = map_tile_height
        # Where the map's top left corner, the corner of square (0, 0), is on
        # the screen, and how far the map has been turned. A point in the map
        # is on the screen at (_x, _y) + _turn(its x and y in the map, _angle).
        self._x = 0
        self._y = 0
        self._angle = 0
        # A turn that rotate() is showing gradually, or None (see _Turn).
        self._turning = None

    def __repr__(self):
        return "<TileMap {!r} with layers {}>".format(self._name, list(self._layers))

    # Reading it like a dictionary of layers

    def __getitem__(self, name):
        try:
            return self._layers[name]
        except KeyError:
            message = "{!r} has no layer named {!r}. Its layers are: {}".format(
                self._name, name, ", ".join(map(repr, self._layers))
            )
            if name in self._groups:
                message = "{!r} is a group of layers, so use level.groups[{!r}].".format(name, name)
            raise KeyError(message) from None

    def __iter__(self):
        return iter(self._layers)

    def __len__(self):
        return len(self._layers)

    def __setitem__(self, name, value):
        raise TypeError(_CHANGE_MAP_ERROR)

    def __delitem__(self, name):
        raise TypeError(_CHANGE_MAP_ERROR)

    def _cannot_change(self, *args, **kwargs):
        raise TypeError(_CHANGE_MAP_ERROR)

    clear = pop = popitem = update = setdefault = _cannot_change

    @property
    def layers(self):
        """The layers, in the order they are drawn."""
        return list(self._layers.values())

    @property
    def groups(self):
        """The groups of layers made in Tiled, by name, like a dictionary:
        level.groups['walls'] works like one list of the tiles in every layer
        in the walls group."""
        return _Groups(self)

    @property
    def cols(self):
        """How many squares wide the map is."""
        return self._cols

    @property
    def rows(self):
        """How many squares tall the map is."""
        return self._rows

    @property
    def tile_width(self):
        """The width of one square of the map on the screen, in whole pixels."""
        return _scaled_size(self._map_tile_width, self._scale)

    @property
    def tile_height(self):
        """The height of one square of the map on the screen, in whole pixels."""
        return _scaled_size(self._map_tile_height, self._scale)

    @property
    def x(self):
        """How far the map has been scrolled right, in pixels: the x of the
        corner of square (0, 0) on the screen."""
        return self._x

    @x.setter
    def x(self, x):
        self._scroll(x - self._x, 0)

    @property
    def y(self):
        """How far the map has been scrolled down, in pixels: the y of the
        corner of square (0, 0) on the screen."""
        return self._y

    @y.setter
    def y(self, y):
        self._scroll(0, y - self._y)

    @property
    def angle(self):
        """How far the map has been turned with rotate(), counterclockwise in
        degrees: 0, 90, 180 or 270. While a turn is being shown, this is the
        angle from before it, until it finishes."""
        self._update_turn()
        return self._angle

    @property
    def rotating(self):
        """True while rotate() is showing a turn, given a duration. The map
        stays as it was until the turn finishes, so games usually skip moving
        things while this is True."""
        self._update_turn()
        return self._turning is not None

    @angle.setter
    def angle(self, angle):
        raise AttributeError(
            "A map's angle can't be set directly. To turn the map, use "
            "level.rotate(90, around=player), which also says what to turn it around."
        )

    @property
    def scale(self):
        """How big the map is drawn: the scale it was loaded with, or the
        one last given to set_scale()."""
        return self._scale

    @scale.setter
    def scale(self, scale):
        raise AttributeError(
            "A map's scale can't be set directly. To make the map bigger or smaller, use "
            "level.set_scale(2, around=player), which also says what stays in place."
        )

    def _to_screen(self, x, y):
        """The screen position of the point x, y pixels from the map's corner,
        before turning."""
        tx, ty = _turn(x, y, self._angle)
        return self._x + tx, self._y + ty

    def _square_topleft(self, col, row):
        """The top left corner on the screen of the square at col, row."""
        w, h = self.tile_width, self.tile_height
        x1, y1 = self._to_screen(col * w, row * h)
        x2, y2 = self._to_screen((col + 1) * w, (row + 1) * h)
        return min(x1, x2), min(y1, y2)

    def _scroll(self, dx, dy):
        """Move the whole map by dx, dy pixels, in one pass over its tiles."""
        if not dx and not dy:
            return
        self._x += dx
        self._y += dy
        for layer in self._layers.values():
            layer._shift(dx, dy)
        turn = self._turning
        if turn is not None and not isinstance(turn.around, Actor):
            # The point being turned around is a point in the world, so it
            # scrolls with the map. (An Actor moves itself.)
            x, y = turn.around
            turn.around = x + dx, y + dy

    def pos_to_map(self, x, y=None):
        """Return the col and row of the square at a position in pixels."""
        if y is None:
            raise TypeError(
                "pos_to_map() needs x and y as two numbers, like "
                "level.pos_to_map(x, y). For a position like pos, write: x, y = pos"
            )
        _check_number("x", x)
        _check_number("y", y)
        # Turn the position back to how it would be on the unturned map.
        map_x, map_y = _turn(x - self._x, y - self._y, -self._angle)
        return (
            math.floor(map_x / self.tile_width),
            math.floor(map_y / self.tile_height),
        )

    def map_to_pos(self, col, row):
        """Return the x and y, in pixels, of the center of the square at col, row."""
        col, row = _check_col_row(col, row)
        return self._to_screen((col + 0.5) * self.tile_width, (row + 0.5) * self.tile_height)

    def follow(self, actor, others=()):
        """Scroll the map so that actor is in the middle of the screen.

        Call it after moving the actor. The map stops scrolling at its edges,
        so the actor walks towards the edge of the screen instead. The actor,
        and every Actor in the list others, move with the map, so they stay
        in the same place in the world.

        Returns how far everything moved, as x, y.
        """
        from . import game

        if game.screen is None:
            raise RuntimeError(
                "level.follow() needs the game window, so call it in start() or update(), "
                "not at the top of your program."
            )
        if isinstance(others, Actor):
            others = [others]

        screen_width, screen_height = game.screen.get_size()
        # The map's edges on the screen, which are swapped round once it's turned
        x1, y1 = self._to_screen(0, 0)
        x2, y2 = self._to_screen(self._cols * self.tile_width, self._rows * self.tile_height)
        dx = self._follow_shift(actor.x, min(x1, x2), abs(x2 - x1), screen_width)
        dy = self._follow_shift(actor.y, min(y1, y2), abs(y2 - y1), screen_height)

        if dx or dy:
            self._scroll(dx, dy)
            for thing in [actor, *others]:
                thing.x += dx
                thing.y += dy
        return dx, dy

    @staticmethod
    def _follow_shift(pos, map_pos, map_size, screen_size):
        """How far to move along one direction to put pos in the middle of the
        screen without showing past the map's edges."""
        if map_size <= screen_size:
            # The whole map fits on the screen, so keep it in the middle.
            return (screen_size - map_size) / 2 - map_pos
        shift = screen_size / 2 - pos
        shift = min(shift, -map_pos)  # the map's left/top edge can't come onto the screen
        shift = max(shift, screen_size - (map_pos + map_size))  # nor its right/bottom edge
        return shift

    def rotate(self, angle, around=None, others=(), duration=0.0, tween="accel_decel"):
        """Turn the whole map by angle degrees, counterclockwise like
        Actor.angle. angle must be a quarter turn: 90, 180, 270, or -90 to
        turn clockwise.

        around is what to turn it around: an Actor (the map turns around its
        pos, so it stays where it is) or an (x, y) position. Leave it out to
        turn around the middle of the screen.

        Every Actor in the list others is carried round with the map, so it
        stays in the same place in the world, but it isn't turned itself: it
        stays upright, so gravity pulls it towards the map's new down.

        duration is how many seconds to spend showing the turn, so that it
        isn't sudden. While it's shown, level.rotating is True and the map
        stays as it was, with collisions and level.angle as before, until the
        turn finishes. tween is how the turn speeds up and slows down, like
        in animate().
        """
        if isinstance(angle, bool) or not isinstance(angle, numbers.Real):
            raise TypeError(f"angle should be a number of degrees, like 90 or -90, not {angle!r}.")
        if angle % 90:
            raise ValueError(
                f"A map can only turn in quarter turns, like 90, 180 or -90, not {angle!r}. "
                "Its tiles collide as rectangles with straight sides, which only works "
                "when they're turned in quarter turns. To make the turn less sudden, "
                "give it a duration in seconds, like level.rotate(90, around=player, duration=0.5)."
            )
        if isinstance(duration, bool) or not isinstance(duration, numbers.Real):
            raise TypeError(f"duration should be a number of seconds, like 0.5, not {duration!r}.")
        if duration < 0:
            raise ValueError(f"duration should be 0 or more seconds, like 0.5, not {duration!r}.")
        tween_function = _check_tween(tween)
        self._pivot(around)  # check around before changing anything
        if isinstance(others, Actor):
            others = [others]
        # A layer of this map given by mistake is already turned with the map.
        others = [
            thing
            for thing in others
            if not (isinstance(thing, Tile) and thing._layer is not None and thing._layer._map is self)
        ]

        # Finish showing an earlier turn first, so this one starts where it ends.
        self._update_turn()
        if self._turning is not None:
            self._finish_turn()

        angle = int(angle)
        if duration and angle:
            if not isinstance(around, Actor):
                around = self._pivot(around)
            self._turning = _Turn(angle, around, others, duration, tween_function, clock.clock)
            self._turning.clock.each_tick(self._tick_turn)
        else:
            self._turn_now(angle, self._pivot(around), others)

    def _turn_now(self, angle, center, others):
        """Turn the map, and the Actors in others, by angle degrees around
        center straight away."""
        angle %= 360
        if not angle:
            return
        center_x, center_y = center

        def turn_point(x, y):
            tx, ty = _turn(x - center_x, y - center_y, angle)
            return center_x + tx, center_y + ty

        self._angle = (self._angle + angle) % 360
        self._x, self._y = turn_point(self._x, self._y)
        for layer in self._layers.values():
            for tile in layer._tiles.values():
                # Turn where the tile is, rather than putting it back in
                # its square, so tiles the game has moved stay moved.
                tile._set_map_angle(self._angle)
                tile.center = turn_point(*tile.center)
        for thing in others:
            thing.pos = turn_point(*thing.pos)

    # Showing a turn gradually. Only the picture turns smoothly: the map
    # itself only ever turns in quarter turns, all at once when the turn
    # finishes, so collisions always work on rectangles with straight sides.
    # Progress comes from the game clock's time, so it pauses with the game,
    # and anything that asks (draw(), rotating, angle) brings it up to date,
    # even if the clock's handlers have been cleared, e.g. by game.restart().

    def _tick_turn(self, dt):
        self._update_turn()

    def _update_turn(self):
        """Bring the turn being shown up to the clock's time, finishing it
        when its duration is up."""
        turn = self._turning
        if turn is None:
            return
        elapsed = turn.clock.t - turn.start
        if elapsed >= turn.duration:
            self._finish_turn()
            return
        turn.shown = turn.angle * turn.tween(elapsed / turn.duration)
        px, py = turn.pivot()
        for entry in turn.others:
            thing, (wx, wy), last = entry
            x, y = thing.pos
            # Whatever moved it since it was last put there, like the game
            # or follow(), moves where it is on the map too.
            if (x, y) != last:
                wx += x - last[0]
                wy += y - last[1]
            tx, ty = rotate_vector(wx - px, wy - py, turn.shown)
            thing.pos = px + tx, py + ty
            entry[1] = (wx, wy)
            entry[2] = thing.pos

    def _finish_turn(self):
        """Stop showing the turn and turn the map for real."""
        turn = self._turning
        self._turning = None
        turn.clock.unschedule(self._tick_turn)
        others = []
        for thing, (wx, wy), last in turn.others:
            x, y = thing.pos
            if (x, y) != last:
                wx += x - last[0]
                wy += y - last[1]
            thing.pos = wx, wy
            others.append(thing)
        self._turn_now(turn.angle, turn.pivot(), others)

    def _pivot(self, around, scaling=False):
        """The point that rotate() turns the map around, or that set_scale()
        keeps in place if scaling is True."""
        if around is None:
            from . import game

            if game.screen is None:
                if scaling:
                    raise RuntimeError(
                        "level.set_scale() keeps the middle of the game window in place, so "
                        "call it in start() or update(), or say what to keep in place, like "
                        "level.set_scale(2, around=player)."
                    )
                raise RuntimeError(
                    "level.rotate() turns the map around the middle of the game window, so "
                    "call it in start() or update(), or say what to turn it around, like "
                    "level.rotate(90, around=player)."
                )
            width, height = game.screen.get_size()
            return width / 2, height / 2
        if isinstance(around, Actor):
            return around.pos
        try:
            x, y = around
        except (TypeError, ValueError):
            raise TypeError(
                f"around should be an Actor or an (x, y) position, not {around!r}."
            ) from None
        _check_number("x", x)
        _check_number("y", y)
        return x, y

    def set_scale(self, scale, around=None, others=()):
        """Make the whole map bigger or smaller: scale is how big to draw it
        compared to Tiled, like the scale given to load_tile_map(). It's the
        new size, not a change, so set_scale(2) and then set_scale(1) puts
        the map back to Tiled's size.

        around is what stays in place: an Actor, which stays in the same
        spot on the map, or an (x, y) position. Leave it out to keep the
        middle of the screen in place.

        Every Actor in the list others moves with the map, so it stays in the
        same place in the world. Actors don't change size, so a game that
        wants them to grow with the map changes their scale too, using what
        set_scale() returns: how many times bigger the map got.

        Changing the scale goes through every tile, so do it now and then,
        like when a power-up starts and ends, not in every frame.
        """
        _check_scale(scale)
        center_x, center_y = self._pivot(around, scaling=True)  # check around before changing anything
        if isinstance(others, Actor):
            others = [others]
        # A layer of this map given by mistake is already scaled with the map.
        others = [
            thing
            for thing in others
            if not (isinstance(thing, Tile) and thing._layer is not None and thing._layer._map is self)
        ]

        # Finish showing a turn first, so the map is scaled the way it ends up.
        self._update_turn()
        if self._turning is not None:
            self._finish_turn()

        old_scale = self._scale
        ratio = scale / old_scale
        # The grid is in whole pixels, so its squares may not grow by exactly
        # ratio. Use how much they really grow, so everything stays lined up.
        grow_x = _scaled_size(self._map_tile_width, scale) / self.tile_width
        grow_y = _scaled_size(self._map_tile_height, scale) / self.tile_height

        def grow(x, y):
            """Move the point x, y on the screen to where it is on the
            scaled map, keeping center_x, center_y in place."""
            # Measure in the map's own directions, since a turned map grows
            # sideways on the screen in its turned directions.
            mx, my = _turn(x - center_x, y - center_y, -self._angle)
            tx, ty = _turn(mx * grow_x, my * grow_y, self._angle)
            return center_x + tx, center_y + ty

        # Tiles the game has moved off their squares stay that far off,
        # scaled with the map, like a moving platform part way along.
        moved = {}
        for layer in self._layers.values():
            for tile in layer._tiles.values():
                left, top = self._square_topleft(tile.map_col, tile.map_row)
                if tile.left != left or tile.top != top:
                    moved[tile] = (tile.left - left, tile.top - top)

        self._x, self._y = grow(self._x, self._y)
        self._scale = scale
        for layer in self._layers.values():
            for tile in layer._tiles.values():
                # A tile the game made a different size keeps its difference.
                tile.scale = scale if tile.scale == old_scale else tile.scale * ratio
                tile._place(tile.map_col, tile.map_row)
                if tile in moved:
                    dx, dy = moved[tile]
                    gx, gy = grow(center_x + dx, center_y + dy)
                    tile.left += gx - center_x
                    tile.top += gy - center_y
        for thing in others:
            thing.pos = grow(*thing.pos)
        return ratio

    def draw(self):
        """Draw every visible layer, in order."""
        self._update_turn()
        turn = self._turning
        if turn is not None and turn.shown % 360:
            from . import game

            if game.screen is not None:
                self._draw_turning(game.screen, turn)
                return
        for layer in self._layers.values():
            layer.draw()

    def _draw_turning(self, screen, turn):
        """Draw the map turned part of the way through a turn. The part of
        the map that turns onto the screen is drawn onto a picture of its
        own, and the picture is turned, so the tiles turn as one picture with
        no gaps between them."""
        px, py = turn.pivot()
        width, height = screen.get_size()
        # The screen's corners turned back: the part of the map they show.
        corners = [
            rotate_vector(x - px, y - py, -turn.shown) for x, y in ((0, 0), (width, 0), (0, height), (width, height))
        ]
        left = math.floor(px + min(x for x, _ in corners)) - 1
        top = math.floor(py + min(y for _, y in corners)) - 1
        right = math.ceil(px + max(x for x, _ in corners)) + 1
        bottom = math.ceil(py + max(y for _, y in corners)) + 1
        picture = pygame.Surface((right - left, bottom - top), pygame.SRCALPHA)
        for layer in self._layers.values():
            layer._draw_shifted(picture, -left, -top)

        turned = pygame.transform.rotate(picture, turn.shown)
        # pygame turns the picture around its middle, so put the middle where
        # turning it around the pivot takes it.
        mx, my = rotate_vector(left + picture.get_width() / 2 - px, top + picture.get_height() / 2 - py, turn.shown)
        screen.blit(turned, (round(px + mx - turned.get_width() / 2), round(py + my - turned.get_height() / 2)))

    def create_tile(self, tile_col, tile_row, tileset=None):
        """Return a new tile showing the image at tile_col, tile_row of the
        tileset. It isn't on the map until you put it there with
        layer.set_tile(col, row, tile).

        tileset is the tileset's name in Tiled. It can be left out if the
        map has only one tileset.
        """
        tile_col, tile_row = _check_tile_col_row(tile_col, tile_row)
        firstgid = self._find_tileset(tileset)
        return self._new_tile(None, self._tilesets[firstgid], firstgid, tile_col, tile_row, 0, 0)

    def _find_tileset(self, name):
        """Return the firstgid of the tileset called name, or of the map's
        only tileset if name is None."""
        names = [ts["name"] for ts in self._tilesets.values()]
        if name is None:
            if len(self._tilesets) == 1:
                return next(iter(self._tilesets))
            raise ValueError(
                "This map has more than one tileset, so say which one to use, e.g. "
                "level.create_tile(tile_col, tile_row, tileset={!r}). Its tilesets are: {}".format(
                    names[0], ", ".join(map(repr, names))
                )
            )
        for firstgid, ts in self._tilesets.items():
            if ts["name"] == name:
                return firstgid
        raise ValueError(
            "There is no tileset named {!r}. This map's tilesets are: {}".format(name, ", ".join(map(repr, names)))
        )

    def _check_on_map(self, col, row):
        cols, rows = self._cols, self._rows
        if cols and not 0 <= col < cols or rows and not 0 <= row < rows:
            raise ValueError(
                f"col {col}, row {row} is off the map. This map is {cols} "
                f"squares wide and {rows} tall, so col goes from 0 to "
                f"{cols - 1} and row from 0 to {rows - 1}."
            )

    def _new_tile(self, layer, tileset, firstgid, tile_col, tile_row, col, row, flip_h=False, flip_v=False, flip_d=False):
        return Tile(
            tileset=tileset,
            tileset_firstgid=firstgid,
            tile_col=tile_col,
            tile_row=tile_row,
            map_col=col,
            map_row=row,
            map_tile_width=self._map_tile_width,
            map_tile_height=self._map_tile_height,
            scale=self._scale,
            flip_h=flip_h,
            flip_v=flip_v,
            flip_d=flip_d,
            layer=layer,
            map_angle=self._angle,
        )


def _load_xml_from_maps(name):
    text = loaders.maps.load(name)
    return ET.fromstring(text)


def _resolve_relative_map_path(base_name, relative_path):
    base_dir = os.path.dirname(base_name)
    if base_dir:
        return os.path.normpath(os.path.join(base_dir, relative_path)).replace("\\", "/")
    return relative_path


def _read_properties(element):
    """Return the custom properties Tiled saved on element as a dict."""
    props = {}
    properties = element.find("properties")
    if properties is None:
        return props

    for prop in properties.findall("property"):
        name = prop.attrib["name"]
        kind = prop.attrib.get("type", "string")

        if kind == "class":
            props[name] = _read_properties(prop)
            continue

        # Text with several lines is saved inside the tag instead of in value.
        value = prop.attrib.get("value")
        if value is None:
            value = prop.text or ""

        if kind == "int":
            value = int(value)
        elif kind == "float":
            value = float(value)
        elif kind == "bool":
            value = value == "true"
        props[name] = value

    return props


def _count_tiles_that_fit(image_length, tile_length, margin, spacing):
    """
    Count how many tiles fit in one direction of a Tiled tileset image.

    In Tiled, margin is the offset from the top/left edge to the first tile.
    It is not necessarily repeated on the far right/bottom edge. Any extra
    pixels after the final tile are just unused image space.
    """
    if tile_length <= 0:
        raise ValueError("tile_length must be greater than 0")

    if margin < 0:
        raise ValueError("margin cannot be negative")

    if spacing < 0:
        raise ValueError("spacing cannot be negative")

    usable_length = image_length - margin
    if usable_length < tile_length:
        return 0

    return (usable_length + spacing) // (tile_length + spacing)


def _load_tilesets(root, tmx_name):
    tilesets = {}

    for ts in root.findall("tileset"):
        firstgid = int(ts.attrib["firstgid"])

        if "source" in ts.attrib:
            tsx_name = _resolve_relative_map_path(tmx_name, ts.attrib["source"])
            ts_root = _load_xml_from_maps(tsx_name)
            tileset_base_name = tsx_name
        else:
            ts_root = ts
            tileset_base_name = tmx_name

        image = ts_root.find("image")
        if image is None:
            raise ValueError("Tileset is missing an <image> tag")

        # For external TSX files, the image path is relative to the TSX file,
        # not necessarily the TMX map that imports it.
        image_name = _resolve_relative_map_path(tileset_base_name, image.attrib["source"])
        tilesheet = loaders.mapimages.load(image_name)

        tile_width = int(ts_root.attrib["tilewidth"])
        tile_height = int(ts_root.attrib["tileheight"])
        spacing = int(ts_root.attrib.get("spacing", 0))
        margin = int(ts_root.attrib.get("margin", 0))

        calculated_columns = _count_tiles_that_fit(
            tilesheet.get_width(),
            tile_width,
            margin,
            spacing,
        )
        calculated_rows = _count_tiles_that_fit(
            tilesheet.get_height(),
            tile_height,
            margin,
            spacing,
        )

        # Tiled writes columns and tilecount into image-based TSX tilesets.
        # Use values when present because they exactly describe how Tiled
        # assigned local tile ids. Fall back to image-based calculation for
        # older or hand-written files.
        columns = int(ts_root.attrib.get("columns", calculated_columns))
        if columns <= 0:
            columns = calculated_columns

        if columns <= 0:
            raise ValueError("Tileset does not contain any columns of tiles")

        tile_count = int(ts_root.attrib.get("tilecount", columns * calculated_rows))
        rows = (tile_count + columns - 1) // columns

        if tile_count <= 0:
            raise ValueError("Tileset does not contain any tiles")

        tile_properties = {}
        for tile in ts_root.findall("tile"):
            props = _read_properties(tile)
            if props:
                tile_properties[int(tile.attrib["id"])] = props

        name = ts_root.attrib.get("name") or ts.attrib.get("name")
        if not name:
            name = os.path.splitext(os.path.basename(image_name))[0]

        tilesets[firstgid] = {
            "name": name,
            "image": tilesheet,
            "image_name": image_name,
            "tile_width": tile_width,
            "tile_height": tile_height,
            "columns": columns,
            "rows": rows,
            "tile_count": tile_count,
            "spacing": spacing,
            "margin": margin,
            "properties": tile_properties,
        }

    return tilesets


def _layers_and_groups(element, parents=()):
    """Yield (element, parents) for the tile layers and groups in element, in
    the order Tiled draws them, including those inside groups. parents is
    the <group> elements it is inside, outermost first."""
    for child in element:
        if child.tag == "layer":
            yield child, parents
        elif child.tag == "group":
            yield child, parents
            yield from _layers_and_groups(child, parents + (child,))


def load_tile_map(tmx_name, scale=1.0):
    """
    Load a Tiled TMX map into a TileMap: a dict of
        {layer_name: TileLayer}
    where each layer works like a list of tile Actors. Groups of layers made
    in Tiled are in level.groups, and each works like one list of the tiles in
    all its layers.

    scale can be a whole number or not, like 2 or 1.5. Tiles are rounded to
    whole pixels so that they meet without gaps.

    The TMX/TSX/image files are loaded through pgzero loaders from the maps folder.
    """
    _check_scale(scale)
    root = _load_xml_from_maps(tmx_name)

    orientation = root.attrib.get("orientation", "orthogonal")
    if orientation != "orthogonal":
        raise ValueError(
            f"{tmx_name!r} is an {orientation} map. Only orthogonal maps, "
            "where the tiles are laid out in a square grid, are supported."
        )
    if root.attrib.get("infinite") == "1":
        raise ValueError(
            f"{tmx_name!r} is an infinite map, which isn't supported. In Tiled, "
            "open Map > Map Properties, untick Infinite, and save the map again."
        )

    tilesets = _load_tilesets(root, tmx_name)

    tile_map = TileMap(
        name=tmx_name,
        map_tile_width=int(root.attrib["tilewidth"]),
        map_tile_height=int(root.attrib["tileheight"]),
        scale=scale,
        cols=int(root.attrib.get("width", 0)),
        rows=int(root.attrib.get("height", 0)),
        tilesets=tilesets,
    )

    made_groups = {}  # <group> element: its TileGroup
    for layer, parents in _layers_and_groups(root):
        name = layer.attrib.get("name", "")
        visible = layer.attrib.get("visible", "1") != "0"
        groups = [made_groups[parent] for parent in parents]

        if layer.tag == "group":
            if name in tile_map._groups:
                raise ValueError(
                    f"{tmx_name!r} has more than one group named {name!r}. "
                    "Give each group a different name in Tiled."
                )
            made_groups[layer] = tile_map._groups[name] = TileGroup(tile_map, name, visible=visible)
            continue

        if name in tile_map._layers:
            raise ValueError(
                f"{tmx_name!r} has more than one layer named {name!r}. "
                "Give each layer a different name in Tiled."
            )
        width = int(layer.attrib["width"])
        height = int(layer.attrib["height"])

        map_layer = TileLayer(tile_map, name, visible=visible, groups=groups)
        tile_map._layers[name] = map_layer
        for group in groups:
            group._layers.append(map_layer)

        data = layer.find("data")
        if data is None or data.text is None:
            continue

        encoding = data.attrib.get("encoding")
        if encoding != "csv":
            raise ValueError(f"Layer '{name}' must use CSV encoding. Found: {encoding!r}")

        gids = [int(v) for v in data.text.split(",") if v.strip()]

        for row in range(height):
            for col in range(width):
                tile_gid = gids[row * width + col]
                if tile_gid == 0:
                    continue

                flipped_h = bool(tile_gid & FLIP_H)
                flipped_v = bool(tile_gid & FLIP_V)
                flipped_d = bool(tile_gid & FLIP_D)
                tile_gid &= GID_MASK

                ts_firstgid = max(gid for gid in tilesets if gid <= tile_gid)
                tileset = tilesets[ts_firstgid]
                local_id = tile_gid - ts_firstgid

                if local_id >= tileset["tile_count"]:
                    raise ValueError(
                        f"Tile gid {tile_gid} points past the end of tileset " f"starting at firstgid {ts_firstgid}."
                    )

                map_layer._tiles[(col, row)] = tile_map._new_tile(
                    map_layer,
                    tileset,
                    ts_firstgid,
                    local_id % tileset["columns"],
                    local_id // tileset["columns"],
                    col,
                    row,
                    flipped_h,
                    flipped_v,
                    flipped_d,
                )

    return tile_map


# The name this function had before it returned a TileMap. Kept so that games
# written with it still run.
load_tile_map_actors = load_tile_map
