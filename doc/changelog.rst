Changelog
=========

Pygame Zero Plus
----------------

1.0.5
~~~~~

* Added ``level.set_scale(scale, around=player, others=enemies)``, which
  makes a tile map bigger or smaller while the game runs, like zooming a
  camera, e.g. for a power-up. The player stays in the same spot on the map,
  and ``follow()``, ``pos_to_map()`` and collisions keep working at the new
  size. ``level.scale`` says the map's scale. See :ref:`tile-map-scale`.

1.0.4
~~~~~

* Groups of layers made in Tiled are in ``level.groups``. Each group works
  like one list of the tiles in all its layers, e.g.
  ``player.collidelist(level.groups['collidable'])``, while ``level.draw()``
  still draws every layer in its own place, like Tiled. See
  :ref:`tile-map-groups`.
* A layer inside a hidden group keeps its own ``visible`` setting, like in
  Tiled, and the group's ``visible`` hides it. Before, the layer's
  ``visible`` was ``False`` when its group was hidden.

1.0.3
~~~~~

* ``level.rotate()`` takes a ``duration`` in seconds, and a ``tween`` like
  ``animate()``, to show a tile map turning smoothly instead of all at once,
  e.g. ``level.rotate(90, around=player, others=enemies, duration=0.5)``.
  The map still only turns in quarter turns: it turns when the turn
  finishes, and ``level.rotating`` is ``True`` until then.

1.0.2
~~~~~

* ``screen.draw`` shapes and ``screen.fill()`` can be see-through. An
  ``(r, g, b, a)`` color used to draw solid, ignoring ``a``; now it blends
  with what's already on the screen. Every ``screen.draw`` method and
  ``screen.fill()`` also take ``opacity``, from ``0.0`` to ``1.0`` like
  ``actor.opacity``, so named colors can be see-through too, e.g.
  ``screen.draw.filled_rect(box, 'black', opacity=0.5)``. Text takes
  ``opacity`` too, and now also uses the ``a`` of an ``(r, g, b, a)`` text
  color. See :ref:`see-through-drawing`.
* Added ``screen.draw.darkness(amount)`` and ``screen.draw.light(pos, radius,
  color, opacity=1.0)``: darken the screen, then shine soft lights through
  the darkness that show the real colors of what's under them. See
  :ref:`lighting`.

1.0.1
~~~~~

* ``load_tile_map()`` works with a decimal ``scale`` like ``1.5``, and type
  checkers such as Pylance no longer flag it. Tiles are rounded to whole
  pixels, so a scale like ``0.7`` no longer leaves one-pixel gaps between
  them. A ``scale`` that isn't a number bigger than 0 gives a clear error.
* Added ``level.rotate(angle, around=player, others=enemies)``, which turns a
  tile map a quarter turn around the player, who stays upright, and
  ``level.angle``. Collisions, ``follow()``, ``pos_to_map()``,
  ``map_to_pos()`` and ``set_tile()`` keep working on a turned map.
* Flipped tiles share their flipped images, like unflipped tiles already did,
  so big maps with many flipped or turned tiles use less memory.

1.0.0 - First stable release
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

From this release on, games written for Pygame Zero Plus keep working with
every 1.x release.

* Enhanced Actors with scaling, flipping, and custom collision rectangles.
* Added ``actor.move_toward(target, speed)``, e.g. to make an enemy chase the
  player.
* Added ``actor.visible``. Hidden actors aren't drawn but still move and
  collide, like ``visible`` in Godot.
* ``Actor()`` accepts ``scale``, ``angle``, ``opacity``, ``flip_h``, ``flip_v``,
  ``flip_d`` and ``visible``, applied before positioning, so the position given is where
  the finished actor ends up, e.g.
  ``Actor('fox', midbottom=(100, HEIGHT), scale=4)``.
* ``Actor()`` no longer silently ignores keyword arguments it doesn't use. It
  says what to write instead: a position pair for ``right=0``, ``pos`` for
  ``position``, or the correct spelling of a typo.
* Added Sprites: animations from a sprite sheet or a list of images, which
  any Actor can play with ``actor.sprite = fox_walk``. Many actors can share
  one Sprite, and animations hold still while the game is paused. A Sprite
  with ``loop=False`` plays once, and plays again if it is set again after
  finishing. Sprite sheet animations can carry on over several rows, and
  sheets with gaps between frames are supported with ``spacing`` and
  ``margin``. Leaving out ``frames`` uses the whole row, apart from empty
  frames at the end.
* Added ``FULLSCREEN = True``, which scales the game to fill the screen while
  keeping its shape and its ``WIDTH`` x ``HEIGHT`` coordinates. F11 switches
  between fullscreen and a window.
* Added support for tilemaps created with Tiled Map Editor.
  ``load_tile_map()`` returns a ``TileMap`` of layers that work like
  lists of tile Actors, so ``player.collidelist(walls)`` and
  ``coins.pop(index)`` work. ``walls.get_tile(col, row)``,
  ``walls.set_tile(col, row, tile)`` and ``walls.remove_tile(col, row)``
  find, place and remove tiles by square, ``level.create_tile(tile_col,
  tile_row)`` makes a new tile from the tileset, and
  ``level.pos_to_map(x, y)`` and ``level.map_to_pos(col, row)`` convert
  between pixels and squares. Maps scroll with ``level.x`` and ``level.y``,
  or with ``level.follow(player)``, which keeps the player in the middle of
  the screen and stops at the map's edges. ``level.cols`` and ``level.rows``
  give the map's size in squares. ``level.draw()`` draws the visible layers,
  and custom properties set in Tiled are in ``tile.properties``.
  ``load_tile_map_actors()``, the name used in the alpha releases, still
  works.
* Actors that are completely off the screen are skipped when drawn, so big tile
  maps draw much faster.
* Added game management and restart functionality. Pausing the game also
  pauses ``clock`` timers, ``animate()`` and Sprite animations.
* Added a ``start()`` hook, called when the game starts and on every restart.
  Games written for Pygame Zero that already use the name ``start`` (for a
  variable, or a function that takes arguments) or ``game`` (for their own
  object) keep working: those are left alone.
* ``screen.draw.rect()`` and ``screen.draw.filled_rect()`` also accept a
  position and size, e.g. ``screen.draw.rect((20, 20), (100, 50), 'red')``.
* ``music.is_playing()`` can check for a particular track, and
  ``music.is_paused()`` was added.
* Documented ``clock.clear()``, which unschedules everything.
* ``storage`` is saved automatically when the game ends, as the documentation
  always said. ``storage.save()`` creates the save folder if it doesn't exist
  yet and writes the file safely, and a damaged save file no longer stops the
  game from starting: it is set aside as a ``.bak`` file.
* Games still run, with silent sound, on computers without a sound device,
  without printing the sound system's errors (e.g. ALSA's on Linux).
* Games no longer print "no fast renderer available" on virtual desktops
  without graphics acceleration.
* Running games one after another in the same Python process (e.g. in Spyder)
  no longer crashes when they play sounds. ``sounds.unload()`` and
  ``unload_all()`` now really reload the sound next time.
* Removed an old macOS workaround that restarted ``pgzrun`` with a different
  Python when run from a virtual environment. pygame 2 doesn't need it.
* Uppercase keyboard names such as ``keyboard.LEFT`` no longer print
  deprecation warnings.
* Changes since the alpha releases: ``SpriteActor`` (use ``Actor``),
  ``Sprite.copy()`` (Sprites can be shared), ``game.start()``, ``game.data``
  (use your own attributes, e.g. ``game.lives``), ``layer.append()`` and
  ``tile.set_map_position()`` (use ``layer.set_tile()``) and the tileset
  ``sheet_w`` and ``sheet_h`` values were removed. A tile's ``map_col``,
  ``map_row``, ``tile_col`` and ``tile_row`` can no longer be assigned.
  Reading ``actor.collision_rect`` gives back what was set. ``tone.play()``
  and ``tone.create()`` take the waveform and volume with or without names.
* Uses pygame-ce on Python 3.10 and newer, and supports Python 3.6 to 3.15.
* Games print a warning, with the commands to fix it, if both ``pygame`` and
  ``pygame-ce``, or both ``pgzero`` and ``pgzero-plus``, are installed.
* The check that image, sound and other file names are lowercase now works the
  same on Windows, macOS and Linux, so a file that only loads on one of them
  is caught on all of them. It no longer needs pywin32.
* The tone generator no longer needs pyfxr. Tones now last exactly as long as
  requested, and waveforms can be given by name, e.g.
  ``tone.play('C4', 1, waveform='square')``.

Original Pygame Zero
--------------------

The following release history is inherited from the original
Pygame Zero project.

1.3 - unreleased
~~~~~~~~~~~~~~~~

* New: :ref:`Actors can be made transparent <transparency>` by assigning to
  ``actor.opacity`` (based on work by Rhys Puddephatt and charlesej)
* New: screen.fill() now takes ``gcolor``, creating a vertical-linear gradient
* New: Added a :ref:`storage API <data-storage>`, which preserves data across
  game runs (based on work by Ian Salmons and Gustavo Ferreira)


1.2 - 2018-02-24
----------------

* New: :ref:`Actors can be rotated <rotation>` by assigning to ``actor.angle``
* New: Actors now have :meth:`~Actor.angle_to()` and
  :meth:`~Actor.distance_to()` methods.
* New: Actors are no longer subclasses of Rect, though they provide the same
  methods/properties. However they are now provided with floating point
  precision.
* New: ``tone.play()`` function to allow playing musical notes.
* New: ``pgzrun.go()`` to allow running Pygame Zero from an IDE (see
  :doc:`ide-mode`).
* New: show joypad icon by default
* Examples: add Asteroids example game (thanks to Ian Salmons)
* Examples: add Flappy Bird example game
* Examples: add Tetra example game (thanks to David Bern)
* Docs: Add a logo, fonts and colours to the documentation.
* Docs: Documentation for the :ref:`anchor point system for Actors <anchor>`
* Docs: Add :doc:`from-scratch` documentation
* Fix: ``on_mouse_move()`` did not correctly handle the ``buttons`` parameter.
* Fix: Error message when resource not found incorrectly named last extension
  searched.
* Fix: Drawing wrapped text would cause crashes.
* Fix: :func:`animate()` now replaces animations of the same property, rather
  than creating two animations which fight.
* Updated ptext to a revision as of 2016-11-17.
* Removed: removed undocumented British English ``centrex``, ``centrey``,
  ``centre`` attribute aliases on ZRect (because they are not Rect-compatible).

1.1 - 2015-08-03
----------------

* Added a spell checker that will point out hook or parameter names that have
  been misspelled when the program starts.
* New ZRect built-in class, API compatible with Rect, but which accepts
  coordinates with floating point precision.
* Refactor of built-in ``keyboard`` object to fix attribute case consistency.
  This also allows querying key state by ``keys`` constants, eg.
  ``keyboard[keys.LEFT]``.
* Provide much better information when sound files are in an unsupported
  format.
* ``screen.blit()`` now accepts an image name string as well as a Surface
  object, for consistency with Actor.
* Fixed a bug with non-focusable windows and other event bugs when running in
  a virtualenv on Mac OS X.
* Actor can now be positioned by any of its border points (eg. ``topleft``,
  ``midright``) directly in the constructor.
* Added additional example games in the ``examples/`` directory.

1.0.2 - 2015-06-04
------------------

* Fix: ensure compatibility with Python 3.2

1.0.1 - 2015-05-31
------------------

This is a bugfix release.

* Fix: Actor is now positioned to the top left of the window if ``pos`` is
  unspecified, rather than appearing partially off-screen.

* Fix: repeating clock events can now unschedule/reschedule themselves

  Previously a callback that tried to unschedule itself would have had no
  effect, because after the callback returns it was rescheduled by the clock.

  This applies also to ``schedule_unique``.

* Fix: runner now correctly displays tracebacks from user code

* New: Eliminate redraws when nothing has changed

  Redraws will now happen only if:

      * The screen has not yet been drawn
      * You have defined an update() function
      * An input event has been fired
      * The clock has dispatched an event


1.0 - 2015-05-29
----------------

* New: Added ``anchor`` parameter to Actor, offering control over where its
  ``pos`` attribute refers to. By default it now refers to the center.

* New: Added Ctrl-Q/⌘-Q as a hard-coded keyboard shortcut to exit a game.

* New: ``on_mouse_*`` and ``on_key_*`` receive ``IntEnum`` values as ``button``
  and ``key`` parameters, respectively. This simplifies debugging and enables
  usage like::

        if button is button.LEFT:


1.0beta1 - 2015-05-19
---------------------

Initial public (preview) release.
