Built-in Objects
================

Pygame Zero provides useful built-in objects to help you make games easily.


.. _window:

The Game Window
---------------

Set these variables at the top of your game to set up its window:

``WIDTH``, ``HEIGHT``
    The size of the window in pixels. The default is 800 by 600.

``TITLE``
    The text in the window's title bar. The default is
    ``'Pygame Zero Game'``.

``ICON``
    The name of an image in the ``images`` directory to show as the window's
    icon. A small square image, such as 32 by 32 pixels, works best.

``FULLSCREEN``
    Set to ``True`` to fill the whole screen. The default is ``False``.

For example::

    WIDTH = 640
    HEIGHT = 480
    TITLE = 'Space Dodge'
    ICON = 'rocket'

These are read again on every frame, so changing them while the game is
running, such as ``TITLE = 'Paused'``, changes the window. Use ``global`` to
change them from inside a function.

.. _fullscreen:

Fullscreen
''''''''''

With ``FULLSCREEN = True``, the game is scaled up to fill the screen. It keeps
its shape, with black bars at the sides or at the top and bottom if the screen
is a different shape. Your game doesn't change at all: it is still ``WIDTH``
by ``HEIGHT`` pixels, so positions, speeds and collisions work exactly as
before, and mouse positions are in game pixels too.

Players can press **F11** to switch between fullscreen and a window, and
**Ctrl+Q** (**⌘+Q** on a Mac) to quit. A fullscreen game has no close button,
so it's worth telling players about these.

The game is scaled without smoothing, so pixel art stays crisp. If the game
fits into the screen a whole number of times, every pixel is the same size.
Otherwise, some pixels are drawn one screen pixel bigger than others, which
can make fine pixel art shimmer slightly as it moves. For pixel art games,
choose a size that divides the screen evenly. For a 1920 by 1080 screen:

======================  =======================
``WIDTH`` x ``HEIGHT``  Each game pixel becomes
======================  =======================
960 x 540               2 x 2 screen pixels
640 x 360               3 x 3 screen pixels
480 x 270               4 x 4 screen pixels
320 x 180               6 x 6 screen pixels
======================  =======================

Make the game no bigger than the screen it will run on. If it has to be shrunk
to fit, thin lines and small text can flicker or disappear.


.. _screen:

Screen
------

.. toctree::
    :hidden:

    ptext

The ``screen`` object represents your game screen.

It is a thin wrapper around a Pygame surface that allows you to easily
draw images to the screen ("blit" them).

.. class:: Screen

    .. attribute:: surface

        The raw `Pygame surface`_ that represents the screen buffer. You can
        use this for advanced graphics operations.

        .. _`Pygame surface`: https://www.pygame.org/docs/ref/surface.html

    .. method:: bounds()

        .. versionadded:: 1.3

        Return a ZRect representing the bounds of the screen.

    .. method:: clear()

        Reset the screen to black.

    .. method:: fill((red, green, blue), [gcolor=(r, g, b)])

        Fill the screen with a solid color.

        .. versionadded:: 1.3

            If ``gcolor`` is given then fill with a gradient, from ``color`` at
            the top of the screen to ``gcolor`` at the bottom.

    .. method:: blit(image, (left, top))

        Draw the image to the screen at the given position.

        ``blit()`` accepts either a Surface or a string as its ``image``
        parameter. If ``image`` is a ``str`` then the named image will be
        loaded from the ``images/`` directory.

    .. method:: draw.line(start, end, (r, g, b), width=1)

        Draw a line from start to end with a certain line width.

    .. method:: draw.circle(pos, radius, (r, g, b), width=1)

        Draw the outline of a circle with a certain line width.

    .. method:: draw.filled_circle(pos, radius, (r, g, b))

        Draw a filled circle.

    .. method:: draw.polygon(points, (r, g, b))

        Draw the outline of a shape with straight sides. ``points`` is a list
        of the ``(x, y)`` corners, in order::

            screen.draw.polygon([(100, 50), (150, 150), (50, 150)], 'red')

    .. method:: draw.filled_polygon(points, (r, g, b))

        Draw a filled shape with straight sides, such as a triangle or a star.

    .. method:: draw.rect(rect, (r, g, b), width=1)
                draw.rect((x, y), (w, h), (r, g, b), width=1)

        Draw the outline of a rectangle with a certain line width.

        Takes a :ref:`Rect <rect>`, or the position of the top-left corner
        and the size of the rectangle::

            screen.draw.rect((20, 20), (100, 50), 'yellow')

    .. method:: draw.filled_rect(rect, (r, g, b))
                draw.filled_rect((x, y), (w, h), (r, g, b))

        Draw a filled rectangle. Like ``draw.rect()``, this takes a
        :ref:`Rect <rect>` or a position and size.

    .. method:: draw.text(text, [pos], **kwargs)

        Draw text.

        There's an extremely rich API for positioning and formatting text; see
        :doc:`ptext` for full details.

    .. method:: draw.textbox(text, rect, **kwargs)

        Draw text, sized to fill the given :ref:`Rect`.

        There's an extremely rich API for formatting text; see
        :doc:`ptext` for full details.

.. tip::

    All of the colors can be specified as ``(r, g, b)`` tuples, or by
    name, using one of :doc:`Pygame's color names <colors_ref>`

.. _see-through-drawing:

See-through drawing
'''''''''''''''''''

Every ``screen.draw`` method, and ``screen.fill()``, takes an ``opacity``
from ``0.0`` (invisible) to ``1.0`` (solid, the default), the same as an
Actor's :ref:`opacity <transparency>`. A see-through shape blends with what
is already on the screen, so draw it after the things it should cover::

    # darken the whole screen to make it night
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), 'black', opacity=0.6)

    # a soft yellow light
    screen.draw.filled_circle((200, 150), 80, 'yellow', opacity=0.3)

    # tint everything blue
    screen.fill('blue', opacity=0.2)

    # see-through text
    screen.draw.text("Paused", center=(WIDTH / 2, HEIGHT / 2), opacity=0.5)

A color can also be an ``(r, g, b, a)`` tuple, where ``a`` goes from ``0``
(invisible) to ``255`` (solid), such as ``(0, 0, 0, 128)`` for half-see-through
black. If a color has an ``a`` and ``opacity`` is given as well, both apply.

.. _lighting:

Lighting
''''''''

.. method:: screen.draw.darkness(amount)

    Darken the whole screen, from ``0.0`` (no change) to ``1.0`` (black).

.. method:: screen.draw.light(pos, radius, color='white', opacity=1.0)

    Draw a soft round light, brightest in the middle and fading out at
    ``radius``. After ``darkness()``, a light shows the real colors of what's
    under it, tinted by ``color``. ``opacity`` makes the light weaker.

Draw the scene, then the darkness, then the lights::

    def draw():
        screen.fill('skyblue')
        for thing in scene:
            thing.draw()
        screen.draw.darkness(0.7)
        screen.draw.light(flashlight_pos, 150)
        screen.draw.light(torch.pos, 120, 'orange', opacity=0.8)
        # anything drawn now isn't darkened, like a score or a glowing torch
        torch.draw()

Without ``darkness()``, a light brightens what's already on the screen.

To make a light flicker like fire, change its ``opacity`` a little every
frame. Changing its ``radius`` works too, but each new size takes a moment the
first time it's used.

.. _rect:

Rect
----

The `Pygame Rect`_ class is available as a built in. This can be used in a
variety of ways, from detecting clicks within a region to drawing a box onto
the screen:

For example, you can draw a box with::

    RED = 200, 0, 0
    BOX = Rect((20, 20), (100, 100))

    def draw():
        screen.draw.rect(BOX, RED)


.. _`Pygame Rect`: https://www.pygame.org/docs/ref/rect.html


Resource Loading
----------------

The ``images`` and ``sounds`` objects can be used to load images and sounds
from files stored in the ``images`` and ``sounds`` subdirectories respectively.
Pygame Zero will handle loading of these resources on demand and will cache
them to avoid reloading them.

Pygame Zero Plus also loads sprite sheets from a ``sprites`` directory (see
:ref:`sprites`) and Tiled maps from a ``maps`` directory (see
:ref:`tile-maps`).

You generally need to ensure that your images are named with lowercase letters,
numbers and underscores only. They also have to start with a letter.

File names like these will work well with the resource loader::

    alien.png
    alien_hurt.png
    alien_run_7.png

These will not work::

    3.png
    3degrees.png
    my-cat.png
    sam's dog.png

The resource loader caches loaded images and sounds. To clear the cache (for
instance, if you are running into memory issues), use the `unload()` and
`unload_all()` functions.

Example::

    cow = Actor('cow')
    images.unload('cow')  # clears the cache of cow.png
    images.unload_all()  # clears all cached image files


Images
''''''

Pygame Zero can load images in ``.png``, ``.gif``, ``.jpg``, ``.bmp`` and
``.webp`` formats. PNG is recommended: it will allow high quality images with
transparency.

We need to ensure an images directory is set up. If your project contains the
following files::

    space_game.py
    images/alien.png

Then ``space_game.py`` could draw the 'alien' sprite to the screen with this
code::

    def draw():
        screen.clear()
        screen.blit('alien', (10, 10))

The name passed to ``blit()`` is the name of the image file within the images
directory, without the file extension.

Or using the :ref:`actor` API, ::

    alien = Actor('alien')

    def draw():
        alien.draw()

There are some restrictions on the file names in both cases: they may only
contain lowercase latin letters, numbers and underscores. This is to prevent
compatibility problems when your game is played on a different operating system
that has different case sensitivity.

Image Surfaces
''''''''''''''

You can also load images from the ``images`` directory using the ``images``
object. This allows you to work with the image data itself, query its
dimensions and so on::

    forest = []
    for i in range(5):
        forest.append(
            Actor('tree', topleft=(images.tree.get_width() * i, 0))
        )

Each loaded image is a Pygame ``Surface``. You will typically use
``screen.blit(...)`` to draw this to the screen. It also provides handy methods
to query the size of the image in pixels:

.. class:: Surface

    .. method:: get_width()

        Returns the width of the image in pixels.

    .. method:: get_height()

        Returns the height of the image in pixels.

    .. method:: get_size()

        Returns a tuple (width, height) indicating the size in pixels of the
        surface.

    .. method:: get_rect()

        Get a :ref:`Rect <rect>` that is pre-populated with the bounds of the image
        if the image was located at the origin.

        Effectively this is equivalent to::

            Rect((0, 0), image.get_size())


Sounds
''''''

Pygame Zero can load sounds in ``.wav`` and ``.ogg`` formats. WAV is great for
small sound effects, while OGG is a compressed format that is more suited to
music. You can find free .ogg and .wav files online that can be used in your
game.

We need to ensure a sounds directory is set up. If your project contains the
following files::

    drum_kit.py
    sounds/drum.wav

Then ``drum_kit.py`` could play the drum sound whenever the mouse is clicked
with this code::

    def on_mouse_down():
        sounds.drum.play()

Each loaded sound is a Pygame ``Sound``, and has various methods to play and
stop the sound as well as query its length in seconds:

.. class:: Sound

    .. method:: play()
        :noindex:

        Play the sound.

    .. method:: play(loops)

        Play the sound, but loop it a number of times.

        :param loops: The number of times to loop. If you pass ``-1`` as the
                      number of times to loop, the sound will loop forever (or
                      until you call :meth:`.Sound.stop()`

    .. method:: stop()

        Stop playing the sound.

    .. method:: get_length()

        Get the duration of the sound in seconds.

    .. method:: set_volume(volume)

        Set how loud this sound plays, from 0 (silent) to 1 (full volume)::

            sounds.explosion.set_volume(0.5)

    .. method:: get_volume()

        Get this sound's volume, from 0 to 1.

You should avoid using the ``sounds`` object to play longer pieces of music.
Because the sounds sytem will fully load the music into memory before playing
it, this can use a lot of memory, as well as introducing a delay while the
music is loaded.

.. _music:

Music
-----

.. versionadded:: 1.1

.. warning::

    The music API is experimental and may be subject to cross-platform
    portability issues.

    In particular:

    * MP3 may not be available on some Linux distributions.
    * Some OGG Vorbis files seem to hang Pygame with 100% CPU.

    In the case of the latter issue, the problem may be fixed by re-encoding
    (possibly with a different encoder).


A built-in object called ``music`` provides access to play music from within
a ``music/`` directory (alongside your ``images/`` and ``sounds/`` directories,
if you have them). The music system will load the track a little bit at a time
while the music plays, avoiding the problems with using ``sounds`` to play
longer tracks.

Another difference to the sounds system is that only one music track can be
playing at a time. If you play a different track, the previously playing track
will be stopped.


.. function:: music.play(name)

    Play a music track from the given file. The track will loop indefinitely.

    This replaces the currently playing track and cancels any tracks previously
    queued with ``queue()``.

    You do not need to include the extension in the track name; for example, to
    play the file ``handel.mp3`` on a loop::

        music.play('handel')

.. function:: music.play_once(name)

    Similar to ``play()``, but the music will stop after playing through once.

.. function:: music.queue(name)

    Similar to ``play_once()``, but instead of stopping the current music, the
    track will be queued to play after the current track finishes (or after
    any other previously queued tracks).

.. function:: music.stop()

    Stop the music.

.. function:: music.pause()

    Pause the music temporarily. It can be resumed by calling
    ``unpause()``.

.. function:: music.unpause()

    Unpause the music.

.. function:: music.is_playing(name=None)

    Returns True if the music is playing (and is not paused), False otherwise.

    If you give a track name, returns True only if that track is the one
    playing::

        if not music.is_playing('boss_theme'):
            music.play('boss_theme')

.. function:: music.is_paused()

    Returns True if the music has been paused with ``pause()``.

.. function:: music.fadeout(duration)

    Fade out and eventually stop the current music playback.

    :param duration: The duration in seconds over which the sound will be faded
                    out. For example, to fade out over half a second, call
                    ``music.fadeout(0.5)``.

.. function:: music.set_volume(volume)

    Set the volume of the music system.

    This takes a number between 0 (meaning silent) and 1 (meaning full volume).

.. function:: music.get_volume()

    Get the current volume of the music system.

.. function:: music.rewind()

    Start the current track again from the beginning.

.. function:: music.get_pos()

    Get how long the current track has been playing, in milliseconds.

.. function:: music.set_pos(seconds)

    Jump to a point in the current track. For OGG files, this is the number of
    seconds from the start of the track.


If you have started a music track playing using :func:`music.play_once()`, you
can use the :func:`on_music_end() hook <on_music_end>` to do something when the
music ends - for example, to pick another track at random.


.. _clock:

Clock
-----

Often when writing a game, you will want to schedule some game event to occur
at a later time. For example, we may want a big boss alien to appear after 60
seconds. Or perhaps a power-up will appear every 20 seconds.

More subtle are the situations when you want to delay some action for a shorter
period. For example you might have a laser weapon that takes 1 second to charge
up.

We can use the ``clock`` object to schedule a function to happen in the
future.

Let's start by defining a function ``fire_laser`` that we want to run in the
future::

    def fire_laser():
        lasers.append(player.pos)

Then when the fire button is pressed, we will ask the ``clock`` to call it for
us after exactly 1 second::

    def on_mouse_down():
        clock.schedule(fire_laser, 1.0)

Note that ``fire_laser`` is the function itself; without parentheses, it is
not being called here! The clock will call it for us.

(It is a good habit to write out times in seconds with a decimal point, like
``1.0``. This makes it more obvious when you are reading it back, that you are
referring to a time value and not a count of things.)

``clock`` provides the following useful methods:

.. class:: Clock

    .. method:: schedule(callback, delay)

        Schedule `callback` to be called after the given delay.

        Repeated calls will schedule the callback repeatedly.

        :param callback: A callable that takes no arguments.
        :param delay: The delay, in seconds, before the function should be
                      called.

    .. method:: schedule_unique(callback, delay)

        Schedule `callback` to be called once after the given delay.

        If `callback` was already scheduled, cancel and reschedule it. This
        applies also if it was scheduled multiple times: after calling
        ``schedule_unique``, it will be scheduled exactly once.

        :param callback: A callable that takes no arguments.
        :param delay: The delay, in seconds, before the function should be
                      called.

    .. method:: schedule_interval(callback, interval)

        Schedule `callback` to be called repeatedly.

        :param callback: A callable that takes no arguments.
        :param interval: The interval in seconds between calls to `callback`.

    .. method:: unschedule(callback)

        Unschedule callback if it has been previously scheduled (either because
        it has been scheduled with ``schedule()`` and has not yet been called,
        or because it has been scheduled to repeat with
        ``schedule_interval()``.

    .. method:: clear()

        Unschedule everything that has been scheduled. Animations started with
        :func:`animate` freeze where they are, and their ``on_finished``
        functions are never called.


Note that the Pygame Zero clock only holds weak references to each callback
you give it. It will not fire scheduled events if the objects and methods are
not referenced elsewhere. This can help prevent the clock keeping objects
alive and continuing to fire unexpectedly after they are otherwise dead.

The downside to the weak references is that you won't be able to schedule
lambdas or any other object that has been created purely to be scheduled. You
will have to keep a reference to the object.

.. _actor:

Actors
------

Once you have many images moving around in a game it can be convenient to have
something that holds in one place the image and where it is on screen. We'll
call each moving image on screen an ``Actor``. You can create an actor by supplying
at least an image name (from the images folder above). To draw the alien talked
about above::

    alien = Actor('alien', (50, 50))

    def draw():
        screen.clear()
        alien.draw()

You can move the actor around by setting its pos attribute in an update::

    def update():
        if keyboard.left:
            alien.x -= 1
        elif keyboard.right:
            alien.x += 1

And you may change the image used to draw the actor by setting its image
attribute to some new image name::

    alien.image = 'alien_hurt'

You can also give an actor a :ref:`Sprite <sprites>` instead of an image name,
to make it play an animation, or a Pygame ``Surface``.

Actors have all the same attributes and methods as :ref:`Rect <rect>`,
including methods like `.colliderect()`__ which can be used to test whether
two actors have collided. Collisions use the actor's
:ref:`collision rectangle <collision-rect>`, which is the whole image unless
you choose a smaller one.

.. __: https://www.pygame.org/docs/ref/rect.html#pygame.Rect.colliderect


Positioning Actors
''''''''''''''''''

If you assign a new value to one of the position attributes then the actor will
be moved. For example::

    alien.right = WIDTH

will position the alien so its right-hand side is set to ``WIDTH``.

Similarly, you can also set the initial position of the actor in the
constructor, by passing one of these as a keyword argument: ``pos``,
``topleft``, ``topright``, ``bottomleft``, ``bottomright``, ``midtop``,
``midleft``, ``midright``, ``midbottom`` or ``center``:

.. image:: _static/actor/anchor_points.png

This can be done during creation or by assigning a pair of x, y co-ordinates.
For example::

    WIDTH = 200
    HEIGHT = 200

    alien = Actor('alien', center=(100,100))

    def draw():
        screen.clear()
        alien.draw()

.. image:: _static/actor/alien_center.png

Each of these takes both an x and a y. A single coordinate such as
``right=WIDTH`` can't place the actor when it is created, so Pygame Zero will
tell you which pair to use instead. To set just one edge, make the actor first
and then set it, as in ``alien.right = WIDTH`` above.

``Actor()`` can also :ref:`scale <scaling>`, :ref:`rotate <rotation>`,
:ref:`flip <flipping>` and :ref:`fade <transparency>` the actor. These are done
before the actor is placed, so the position you give is where the finished
actor ends up. For example, this fox is four times bigger and still stands on
the bottom of the screen::

    fox = Actor('fox', midbottom=(100, HEIGHT), scale=4)

``Actor()`` accepts a position, ``anchor``, ``collision_rect``, ``scale``,
``angle``, ``opacity``, ``flip_h``, ``flip_v``, ``flip_d`` and ``visible``. If
you give it anything else, or misspell one of these, it tells you what to
change.

Changing ``center=(100, 100)`` to ``midbottom=(100, 200)`` gives you:

.. image:: _static/actor/alien_midbottom.png

If you don't specify an initial position, the actor will initially be
positioned in the top-left corner (equivalent to ``topleft=(0, 0)``).

.. tip::

    To stop an actor from leaving the screen, move it back inside after
    moving it, instead of checking each edge yourself::

        def update():
            if keyboard.left:
                player.x -= 5
            if keyboard.right:
                player.x += 5
            player.clamp_ip(screen.bounds())

.. _anchor:

Anchor point
''''''''''''

Actors have an "anchor position", which is a convenient way to position the
actor in the scene. By default, the anchor position is the center, so the
``.pos`` attribute refers to the center of the actor (and so do the ``x`` and
``y`` coordinates). It's common to want to set the anchor point to another
part of the sprite (perhaps the feet - so that you can easily set the Actor to
be "standing on" something)::

    alien = Actor('alien', anchor=('center', 'bottom'))
    spaceship = Actor('spaceship', anchor=(10, 50))

``anchor`` is specified as a tuple ``(xanchor, yanchor)``, where the values can
be floats or the strings ``left``, ``center``/``middle``, ``right``, ``top`` or
``bottom`` as appropriate.


.. _rotation:

Rotation
''''''''

.. versionadded:: 1.2

The ``.angle`` attribute of an Actor controls the rotation of the sprite, in
degrees, anticlockwise (counterclockwise).

The center of rotation is the Actor's :ref:`anchor point <anchor>`.

Note that this will change the ``width`` and ``height`` of the Actor.

For example, to make an asteroid sprite spinning slowly anticlockwise in
space::

    asteroid = Actor('asteroid', center=(300, 300))

    def update():
        asteroid.angle += 1

To have it spin clockwise, we'd change ``update()`` to::

    def update():
        asteroid.angle -= 1

As a different example, we could make an actor ``ship`` always face the mouse
pointer. Because :meth:`~Actor.angle_to()` returns 0 for "right", the sprite we
use for "ship" should face right::

    ship = Actor('ship')

    def on_mouse_move(pos):
        ship.angle = ship.angle_to(pos)

.. image:: _static/rotation.svg
    :alt: Diagram showing how to set up sprites for rotation with angle_to()

Remember that angles loop round, so 0 degrees == 360 degrees == 720 degrees.
Likewise -180 degrees == 180 degrees.


Distance, angle and moving towards
''''''''''''''''''''''''''''''''''

.. versionadded:: 1.2

Actors have convenient methods for calculating their distance or angle to other
Actors or ``(x, y)`` coordinate pairs, and for moving towards them.

.. method:: Actor.move_toward(target, speed)

    Move this actor up to ``speed`` pixels in a straight line towards target.
    It stops on the target instead of going past it. Call it from
    ``update()`` to keep moving, for example to make an enemy chase the
    player::

        def update():
            enemy.move_toward(player, 2)

    A negative ``speed`` moves away from the target instead.

.. method:: Actor.distance_to(target)

    Return the distance from this actor's position to target, in pixels.


.. method:: Actor.angle_to(target)

    Return the angle from this actor's position to target, in degrees.

    This will return a number between -180 and 180 degrees. Right is 0 degrees
    and the angles increase going anticlockwise.

    Therefore:

    * Left is 180 degrees.
    * Up is 90 degrees.
    * Down is -90 degrees.


.. _transparency:

Transparency
''''''''''''

.. versionadded:: 1.3

In some cases it is useful to make an Actor object partially transparent. This
can be used to fade it in or out, or to indicate that it is "disabled".

The ``.opacity`` attribute of an Actor controls how transparent or opaque it
is.

* When an actor is not at all transparent, we say it is "opaque" and it has
  ``opacity`` of ``1.0``, and you can't see through it at all.
* When an actor is completely transparent, it has an ``opacity`` of ``0.0``.
  This will make it completely invisible.

To make an actor that is half-transparent (like a ghost), you could write::

    ghost = Actor('ghost')
    ghost.opacity = 0.5

This diagram shows the scale; the grey checkerboard is used to give the sense
of transparency:

.. image:: _static/opacity.svg
    :alt: The opacity scale in Pygame Zero.

.. tip::

    The order in which you draw overlapping transparent objects still matters.
    A ghost seen through a window looks slightly different to a window seen
    through a ghost.


.. _visible:

Showing and hiding
''''''''''''''''''

Set ``.visible`` to ``False`` to hide an actor, and back to ``True`` to show it
again. A hidden actor's ``draw()`` does nothing, so you can keep drawing
everything in a list without checking each one::

    secret_door = Actor('door', pos=(400, 300), visible=False)

    def on_key_down(key):
        if key == keys.E:
            secret_door.visible = True

This makes it easy to make the player flash for a moment after being hit,
by hiding them for 5 frames out of every 10::

    def update():
        if player.invincible:
            player.visible = game.frame_count % 10 < 5

Hiding an actor only stops it being drawn, as ``visible`` does in Godot. It
still moves, collides, and keeps playing its :ref:`Sprite <sprites>`.

.. tip::

    Because a hidden actor still collides, hiding a collected coin isn't
    enough: the player would collect it again. Remove it from its list
    instead::

        for coin in coins[:]:
            if player.colliderect(coin):
                coins.remove(coin)
                game.add_score(1)


.. _scaling:

Scaling
'''''''

The ``.scale`` attribute of an Actor makes it bigger or smaller. ``1.0`` is the
image's normal size, ``2.0`` is twice as big and ``0.5`` is half the size::

    boss = Actor('alien', center=(400, 300), scale=3)

    def on_key_down():
        boss.scale = 4  # it can also change during the game

Its ``width``, ``height`` and collision rectangle change size too. A scale
below ``0`` counts as ``0``; to mirror an actor, use :ref:`flipping <flipping>`
instead.

When the scale changes during the game, the actor grows or shrinks around its
:ref:`anchor point <anchor>`, which stays still. The anchor is the center
unless you choose another one, so by default the actor grows in every
direction. For a character standing on the ground, put the anchor at its feet
so that it grows upwards and its feet stay where they are::

    hero = Actor('hero', midbottom=(100, 400), anchor=('center', 'bottom'))

    def on_key_down():
        hero.scale = 2  # still standing at y=400


.. _flipping:

Flipping
''''''''

Setting ``.flip_h`` to ``True`` mirrors an Actor's image from left to right,
and ``.flip_v`` flips it upside down. This saves drawing a second image for a
character that can face either way::

    def update():
        if keyboard.left:
            player.x -= 3
            player.flip_h = True
        elif keyboard.right:
            player.x += 3
            player.flip_h = False

``.flip_d`` flips the image along its diagonal, swapping its width and height.
This is the third kind of flip that `Tiled`_ uses for map tiles. Together with
``flip_h`` and ``flip_v`` it can turn a tile to face any of the four
directions.


.. _collision-rect:

Collision rectangle
'''''''''''''''''''

Many images have empty, transparent space around the character. By default,
an actor collides using its whole image, so two actors can "collide" when only
their empty space touches.

Give an actor a smaller ``collision_rect`` to fix this. It can be set when
the actor is created, or changed later:

* ``(width, height)`` - a rectangle of this size in the middle of the image.
* ``(width, height, offset_x, offset_y)`` - the same, but with its center moved
  ``offset_x`` pixels right and ``offset_y`` pixels down from the image's
  center.
* ``None`` - use the whole image again.

Reading ``collision_rect`` gives back what was set, or ``None``.

For example::

    # Only a 30x40 area, 10 pixels below the image's center, counts
    alien = Actor('alien', collision_rect=(30, 40, 0, 10))

The collision rectangle becomes the actor's rectangle: ``pos``, ``x``, ``y``,
``width``, ``height``, the anchor point and methods like ``colliderect()``
all use it. The image is still drawn in full around it. The collision
rectangle grows and shrinks with :ref:`scale <scaling>` and turns with
:ref:`flips <flipping>` and :ref:`rotation <rotation>`.

.. method:: Actor.draw_collision_rect()

    Draw the collision rectangle as a red outline. Call this in ``draw()``,
    after drawing the actor, to check that the rectangle is where you expect.


To animate an actor, give it a :ref:`Sprite <sprites>`.

.. _`Tiled`: https://www.mapeditor.org/


.. _sprites:

Sprite Animations
-----------------

A ``Sprite`` is one animation, such as walking or jumping: its frames, how
fast to play them, and whether to loop. Give an :ref:`Actor <actor>` a Sprite
instead of an image name, and the actor plays it, moving on to the next frame
by itself each time it is drawn.

The frames usually come from a sprite sheet: one image that contains every
frame, laid out in a grid. Each row holds one animation, with its frames side
by side and all the same size. Put sprite sheets in a ``sprites`` directory
next to your game::

    platformer.py
    sprites/hero.png

Then make a Sprite for each row you want to use::

    # hero.png has 48x48 frames. Row 0 has 4 standing frames and
    # row 1 has 6 walking frames.
    standing = Sprite('hero', frame_width=48, frame_height=48, row=0, frames=4, fps=6)
    walking = Sprite('hero', frame_width=48, frame_height=48, row=1, frames=6, fps=12)

    hero = Actor(standing, pos=(100, 300))

    def update():
        if keyboard.right:
            hero.x += 3
            hero.sprite = walking
        else:
            hero.sprite = standing

    def draw():
        screen.clear()
        hero.draw()

Frames are read like a book: from the left of the row, across, and on to the
start of the next row if you ask for more frames than fit in one row. This
suits sheets where one animation fills several rows, such as an explosion
drawn as a 5 by 5 grid::

    explosion = Sprite('explosion', frame_width=64, frame_height=64, frames=25, loop=False)

Some sheets leave a gap between frames, or around the edge of the sheet. Give
these as ``spacing`` and ``margin``, in pixels, the same as in Tiled::

    walking = Sprite('robot', frame_width=32, frame_height=32, row=2,
                     spacing=2, margin=1)

Instead of a sprite sheet, a Sprite can be made from a list of image names in
the ``images`` directory::

    flapping = Sprite(['bird1', 'bird2', 'bird3'], fps=8)

Many actors can share one Sprite. Each actor keeps track of its own frame, but
actors that start playing at the same moment stay in step. To make them look
less like a marching band, start each one on a different frame::

    enemies = [Actor(walking, pos=(x, 300)) for x in range(100, 600, 100)]
    for n, enemy in enumerate(enemies):
        enemy.frame = n % 6   # walking has 6 frames

An actor can switch between Sprites and still images. Use ``sprite`` for
Sprites and ``image`` for image names. Whichever you set last is what the actor
shows::

    hero.sprite = walking      # plays the animation; hero.image is now ''
    hero.image = 'hero_hurt'   # shows the image; hero.sprite is now None

    if hero.sprite == walking:
        ...

Each only takes its own kind of thing: ``hero.image = walking`` gives an error
telling you to use ``hero.sprite``. The one place you can give either is when
making the actor, as in ``Actor(walking)`` or ``Actor('hero_hurt')``.

Some animations, such as an attack, should play once and then go back to
another animation. Make the Sprite with ``loop=False``, then check
``animation_finished`` in ``update()``::

    attack = Sprite('hero', frame_width=48, frame_height=48, row=2, frames=5,
                    fps=12, loop=False)

    def on_key_down(key):
        if key == keys.SPACE:
            hero.sprite = attack

    def update():
        if hero.sprite == attack and hero.animation_finished:
            hero.sprite = standing

.. class:: Sprite(image_name, frame_width=None, frame_height=None, row=0, frames=None, fps=10, transparent_color=None, loop=True, spacing=0, margin=0)

    One animation.

    :param image_name: The name of the sprite sheet in the ``sprites``
                       directory, without the file extension. Or a list of
                       image names in the ``images`` directory, in which case
                       only ``fps`` and ``loop`` are used.
    :param frame_width: The width of each frame, in pixels.
    :param frame_height: The height of each frame, in pixels.
    :param row: Which row of the sheet the animation starts on. The top row
                is ``0``.
    :param frames: How many frames the animation has, starting at the left
                   edge of ``row``. If there are more than fit in the row, it
                   carries on at the start of the next row. Leave it out to
                   use every frame in the row, apart from any completely
                   empty frames at the end of the row. Give ``frames`` if
                   your animation is meant to end on a blank frame.
    :param fps: How many frames to show each second.
    :param transparent_color: A color to make see-through, for sheets that
                              have a background color instead of
                              transparency. ``-1`` uses the color of each
                              frame's top-left pixel.
    :param loop: If ``False``, the animation stops on its last frame instead
                 of starting again.
    :param spacing: The gap between frames on the sheet, in pixels.
    :param margin: The gap around the edge of the sheet, in pixels.

These Actor attributes and methods control the Sprite it is playing:

.. attribute:: Actor.sprite

    The Sprite being played, or ``None`` for a still image. Assigning a
    different Sprite switches animation and starts the new one from its first
    frame. Assigning the Sprite that is already playing does nothing, so it is
    safe to do every frame, unless that Sprite has finished, in which case it
    plays again. Assigning ``None`` stops on the current frame.

.. attribute:: Actor.frame

    The number of the frame showing, starting from ``0``. Assign to it to jump
    to another frame.

.. attribute:: Actor.animation_finished

    ``True`` once a Sprite with ``loop=False`` has played to the end. For
    example, to remove an explosion once it has finished::

        def update():
            for boom in explosions[:]:
                if boom.animation_finished:
                    explosions.remove(boom)

.. method:: Actor.reset_animation()

    Play the Sprite again from its first frame.

.. method:: Actor.pause_animation()

    Stop on the current frame.

.. method:: Actor.resume_animation()

    Carry on animating after ``pause_animation()``.

.. attribute:: Actor.animation_paused

    ``True`` while the animation is paused.

While the whole game is paused with :meth:`game.pause() <Game.pause>`, every
actor holds its current frame, and carries on from it after ``game.resume()``.
:ref:`Clock <clock>` timers and :func:`animate` wait too.


.. _tile-maps:

Tile Maps
---------

`Tiled`_ is a free map editor for building game levels out of small square
tiles. Pygame Zero Plus can load maps saved by Tiled, so you can design a
level in Tiled and turn every tile into an :ref:`Actor <actor>`.

Save the map (``.tmx``), any external tilesets (``.tsx``) and the tileset
images together in a ``maps`` directory next to your game::

    adventure.py
    maps/level1.tmx
    maps/terrain.tsx
    maps/terrain.png

A few settings in Tiled matter:

* The map must be orthogonal (a square grid) and not infinite. These are the
  defaults when you make a new map. To change an infinite map, open
  **Map > Map Properties** and untick **Infinite**.
* Tile layers must be saved in CSV format, which is Tiled's default.
* Each tile layer needs a different name, and so does each group. Tile layers
  inside groups are loaded too (see :ref:`tile-map-groups`); object layers and
  image layers are ignored.

Big maps are fine: tiles that are off the screen are skipped when drawn, and
every tile of the same kind shares one image.

.. function:: load_tile_map(tmx_name, scale=1)

    Load a Tiled map from the ``maps`` directory. The extension is optional.

    Returns a :class:`TileMap`. Get each tile layer from it by its name in
    Tiled, like a dictionary: ``level['walls']``. A layer works like a list of its tiles, and each tile is an
    Actor, so you can draw it, move it and check it for collisions.

    :param scale: Draw the map bigger or smaller. ``2`` makes every tile, and
                  the space between them, twice the size, and ``0.5`` half the
                  size. Tiles are rounded to whole pixels so that they meet
                  without gaps: 16 pixel tiles with ``scale=1.3`` are 21
                  pixels. Pixel art looks sharpest with whole numbers or
                  halves, like ``2`` or ``1.5``.

For example, with a map that has layers called ``ground``, ``walls`` and
``coins``::

    WIDTH = 640
    HEIGHT = 480

    level = load_tile_map('level1')
    ground = level['ground']
    walls = level['walls']
    coins = level['coins']

    player = Actor('player', pos=(100, 100))

    def update():
        old_pos = player.pos
        if keyboard.left:
            player.x -= 2
        if keyboard.right:
            player.x += 2
        if player.collidelist(walls) != -1:
            player.pos = old_pos          # Don't walk through walls

        coin_index = player.collidelist(coins)
        if coin_index != -1:
            coins.pop(coin_index)         # Collect the coin

    def draw():
        screen.clear()
        level.draw()
        player.draw()

``level.draw()`` draws every layer from the bottom of Tiled's **Layers** list
to the top, so the map looks the way it does in Tiled. You can still
draw tiles yourself instead, e.g. ``for tile in ground + walls: tile.draw()``.

Tiles that were flipped or rotated in Tiled keep those changes, using the
actor's :ref:`flip attributes <flipping>`.


Rows and columns
''''''''''''''''

A map is a grid of squares. Each square has a column (``col``), counting from
0 at the left, and a row, counting from 0 at the top. A layer has at most one
tile in each square, and every tile knows its square as ``tile.map_col`` and
``tile.map_row``.

::

    wall = walls.get_tile(3, 4)        # the tile at col 3, row 4, or None
    walls.remove_tile(3, 4)            # take away the tile at col 3, row 4, if there is one

To add a tile, create it with ``level.create_tile(tile_col, tile_row)``, giving
the column and row of its image in the tileset, then put it in a square with
``set_tile()``::

    wall = level.create_tile(3, 8)     # a new tile showing image col 3, row 8 of the tileset
    walls.set_tile(5, 4, wall)         # put it at col 5, row 4 of the map

If the map uses more than one tileset, say which one by its name in Tiled:
``level.create_tile(3, 8, tileset='dungeon')``. To change the image of a tile
already on the map, use ``set_tile_image()``::

    wall = walls.get_tile(5, 4)
    if wall:
        wall.set_tile_image(4, 8)      # show image col 4, row 8 of the tileset instead

To find the square at a position on the screen, such as where the player is or
where the mouse was clicked, use ``level.pos_to_map(x, y)``.
``level.map_to_pos(col, row)`` goes the other way and gives the position of the
center of a square::

    def on_mouse_down(pos):
        x, y = pos
        col, row = level.pos_to_map(x, y)
        walls.remove_tile(col, row)       # Click a wall to knock it down

    player.pos = level.map_to_pos(5, 2)   # Stand in the middle of a square


Scrolling
'''''''''

Change the map's ``x`` and ``y`` to scroll it. Every tile in every layer moves
with it, and ``set_tile()``, ``pos_to_map()`` and ``map_to_pos()`` keep
working::

    def update():
        if keyboard.right:
            level.x -= 3                  # Scroll left as the player goes right

For a map bigger than the screen, the easiest way to scroll is to let the map
follow the player. Move the player as usual, bumping into walls and all, then
call ``level.follow(player)``. It scrolls the map so the player is in the
middle of the screen, and moves the player with it. At the edges of the map it
stops scrolling, so the player walks towards the edge of the screen instead::

    def start():
        player.pos = level.map_to_pos(60, 40)   # Start in a square of the world

    def update():
        if keyboard.right:
            player.x += 3
            ...                                 # Check for walls, as usual
        level.follow(player)

Actors that aren't part of the map, such as coins or other characters, have to
scroll with it too, or they would slide across the ground. Give them to
``follow()`` as a list::

    level.follow(player, coins)

Anything drawn at a fixed place on the screen, such as a score with
``screen.draw.text()``, isn't affected, because ``follow()`` only moves the map
and the actors you give it.


Turning the map
'''''''''''''''

``level.rotate(90, around=player)`` turns the whole map a quarter turn around
the player, counterclockwise like an Actor's ``angle``. Use ``180`` for a half
turn, or ``-90`` to turn clockwise. Only quarter turns work, because tiles
collide as rectangles with straight sides.

The player stays where it is and stays upright, so gravity now pulls it towards
another side of the map: floors become walls and walls become floors. Give
``rotate()`` the other actors in the world that aren't part of the map, such
as enemies, as a list, like ``follow()``. They're carried round with the map,
and stay upright too::

    def on_key_down(key):
        if key == keys.Q:
            level.rotate(90, around=player, others=enemies)
        elif key == keys.E:
            level.rotate(-90, around=player, others=enemies)

After turning, ``follow()``, ``pos_to_map()``, ``map_to_pos()``,
``set_tile()`` and collisions all keep working, and ``level.angle`` says how
far the map has been turned. A tile's ``flip_h``, ``flip_v`` and ``flip_d``
are still the flips set in Tiled; the map's turn is added on top when it's
drawn.

The player doesn't turn, so in a narrow space a player that's taller than it
is wide can end up overlapping a wall after a turn. Check with
``player.collidelist(walls)`` after turning, and turn back if it does.

A sudden quarter turn can be hard to follow. Give ``rotate()`` a
``duration`` in seconds to show the map turning smoothly instead::

    level.rotate(90, around=player, others=enemies, duration=0.5)

Only the picture turns smoothly. The map stays as it was until the turn
finishes, and then turns the whole quarter turn at once, so collisions keep
working on straight-sided rectangles the whole time. While the turn is being
shown, ``level.rotating`` is ``True``. Most games pause their movement until
it's done, so that the player doesn't keep falling the old way while the
screen turns::

    def update():
        if level.rotating:
            return
        # ...move the player, check collisions...

The turn speeds up and then slows down. To change that, pass ``tween``, the
same as for :func:`animate`, e.g. ``tween='linear'`` or
``tween='bounce_end'``. Calling ``rotate()`` again before a turn finishes
finishes the first turn at once and then starts the new one. Like
``animate()``, the turn waits while the game is paused.


.. _tile-map-scale:

Zooming the map
'''''''''''''''

``level.set_scale(3, around=player)`` makes the whole map bigger or smaller
while the game runs, like zooming a camera in or out. The number is the new
size compared to Tiled, the same as the ``scale`` given to
:func:`load_tile_map`, so ``set_scale(1)`` puts it back to Tiled's size.
``level.scale`` says what it is now.

The player stays in the same spot on the map. Give ``set_scale()`` the other
actors in the world as a list, like ``follow()``, and they move with the map
too. Actors don't change size by themselves, so to make them grow with the
map, change their ``scale`` too. ``set_scale()`` returns how many times
bigger the map got, which makes that easy::

    def zoom_out():
        global speed
        grow = level.set_scale(1, around=player, others=enemies)
        for actor in [player] + enemies:
            actor.scale *= grow
        speed *= grow           # cross the map just as fast as before

    def zoom_back_in():
        level.set_scale(2, around=player, others=enemies)
        # ...and change the actors' scale and speed back the same way

After zooming, ``follow()``, ``pos_to_map()``, ``map_to_pos()``,
``set_tile()`` and collisions all keep working with the new size. Tiles the
game has moved off their squares, such as moving platforms, stay the same
distance along, scaled with the map.

Changing the scale goes through every tile on the map. With a couple of
thousand tiles that takes about one frame (a sixtieth of a second), which is
fine for a power-up that starts and ends, but don't change it in every frame
to animate a zoom.


Properties
''''''''''

In Tiled you can give each kind of tile custom properties, such as
``solid``, ``damage`` or ``ladder``: select the tile in the tileset and add
them in the **Properties** panel. Every tile of that kind then has them in
``tile.properties``::

    def touching_lava():
        for tile in ground:
            if player.colliderect(tile) and tile.properties.get('lava'):
                return True
        return False

Use ``properties.get('lava')`` rather than ``properties['lava']`` so that tiles
without the property count as ``None`` instead of causing an error.

A layer that is hidden in Tiled isn't drawn by ``level.draw()``, but its tiles
can still be checked for collisions. That makes a hidden layer handy for
marking where the walls are.


.. _tile-map-groups:

Groups of layers
''''''''''''''''

A big map often has many layers that stack on top of each other: water,
buildings, windows, doors. In Tiled you can put layers in a group (**Layer >
Group Layers**), like a folder in the **Layers** list. Get a group from
``level.groups`` by its name. It works like one list of the tiles in all its
layers, so you can check them all for collisions at once::

    level = load_tile_map('town')
    walls = level.groups['collidable']     # the tiles in every layer of the group

    def update():
        old_pos = player.pos
        # ...move the player...
        if player.collidelist(walls) != -1:
            player.pos = old_pos

``level.draw()`` still draws each layer in its own place, the same as Tiled,
so a group doesn't change what the map looks like. Each layer in a group can
still be used on its own too, like ``level['windows']``. A group can have the
same name as a layer, because the groups are in ``level.groups`` and the
layers are in ``level``.

A group that is hidden in Tiled hides every layer in it, and so does setting
``group.visible = False``. Setting it back to ``True`` shows its layers again,
except the ones that are hidden themselves.


.. class:: TileMap

    The map returned by :func:`load_tile_map`. Get a :class:`TileLayer` by
    its name, like a dictionary: ``level['walls']`` is the ``walls`` layer,
    and ``level.get('walls')`` gives ``None`` if there is no such layer. The
    layers can't be added, removed or replaced; change the tiles in a layer
    instead.

    .. attribute:: layers

        A list of the layers, in the order they are drawn. Layers inside
        groups are in this list too, in their place.

    .. attribute:: groups

        The groups of layers made in Tiled, read like a dictionary of
        :class:`TileGroup`: ``level.groups['walls']``. Groups inside groups
        are here too.

    .. attribute:: x
                   y

        Where the map is on the screen: the corner of square ``(0, 0)``.
        Change these to scroll the map.

    .. attribute:: angle

        How far the map has been turned with ``rotate()``, counterclockwise
        in degrees: ``0``, ``90``, ``180`` or ``270``. It can be read but not
        assigned. While a turn with a ``duration`` is being shown, it's the
        angle from before the turn.

    .. attribute:: rotating

        ``True`` while ``rotate()`` is showing a turn that was given a
        ``duration``, and ``False`` the rest of the time.

    .. attribute:: scale

        How big the map is drawn compared to Tiled: the ``scale`` it was
        loaded with, or the one last given to ``set_scale()``. It can be read
        but not assigned.

    .. attribute:: cols
                   rows

        The size of the map, in squares.

    .. attribute:: tile_width
                   tile_height

        The size of one square on the screen, in whole pixels, after
        ``scale``.

    .. method:: draw()

        Draw every visible layer, in order.

    .. method:: pos_to_map(x, y)

        Return the ``col, row`` of the square at a position on the screen.
        Positions off the map give squares off the map, such as ``-1``.

    .. method:: map_to_pos(col, row)

        Return the ``x, y`` on the screen of the center of a square.

    .. method:: follow(actor, others=[])

        Scroll the map so ``actor`` is in the middle of the screen, without
        scrolling past the map's edges. ``actor`` and every Actor in the list
        ``others`` move with the map, so they stay in the same place in the
        world. Call it in ``update()`` after moving the actor. Returns how far
        everything moved, as ``x, y``.

    .. method:: rotate(angle, around=None, others=[], duration=0, tween='accel_decel')

        Turn the whole map by ``angle`` degrees, counterclockwise like
        ``Actor.angle``. ``angle`` must be a quarter turn, such as ``90``,
        ``180`` or ``-90``. ``around`` is an Actor, which stays where it is,
        or an ``(x, y)`` position; leave it out to turn around the middle of
        the screen. Every Actor in the list ``others`` is carried round with
        the map but isn't turned itself.

        With a ``duration`` in seconds, the turn is shown smoothly over that
        time, speeding up and slowing down as ``tween`` says (see
        :func:`animate`). The map itself turns when the turn finishes; until
        then, ``rotating`` is ``True``.

    .. method:: set_scale(scale, around=None, others=[])

        Make the whole map bigger or smaller. ``scale`` is the new size
        compared to Tiled, like the ``scale`` given to :func:`load_tile_map`.
        ``around`` is what stays in place: an Actor, which stays in the same
        spot on the map, or an ``(x, y)`` position; leave it out to keep the
        middle of the screen in place. Every Actor in the list ``others``
        moves with the map but doesn't change size. Returns how many times
        bigger the map got, e.g. ``0.5`` when going from ``2`` to ``1``. See
        :ref:`tile-map-scale`.

    .. method:: create_tile(tile_col, tile_row, tileset=None)

        Return a new tile showing the image at ``tile_col``, ``tile_row`` of
        the tileset, counting from 0 at the top left. The tile isn't on the
        map until you put it in a layer with ``set_tile()``. ``tileset`` is
        the tileset's name in Tiled, and can be left out if the map has only
        one tileset.


.. class:: TileLayer

    One layer of a map. It works like a list of its tiles, so you can use
    ``player.collidelist(walls)``, ``walls[i]``, ``walls.pop(i)``,
    ``walls.remove(tile)``, ``for tile in walls``, ``len(walls)`` and
    ``walls + ground``.

    .. attribute:: name

        The layer's name in Tiled.

    .. attribute:: visible

        Whether ``draw()`` draws the layer. This starts as it was in Tiled.
        A layer in a hidden group isn't drawn either, whatever this says.

    .. method:: pop(index=-1)

        Remove the tile at ``index`` and return it, like a list.

    .. method:: remove(tile)

        Remove ``tile`` from the layer, like a list.

    .. method:: clear()

        Remove every tile from the layer.

    .. method:: get_tile(col, row)

        Return the tile in a square, or ``None`` if the square is empty.

    .. method:: set_tile(col, row, tile)

        Put ``tile`` in a square, replacing any tile already there, and return
        it. Make the tile with :meth:`TileMap.create_tile`. A tile can only be
        in one square, so setting the same tile again moves it.

    .. method:: remove_tile(col, row)

        Remove the tile in a square, if there is one. Returns the removed
        tile, or ``None`` if the square was empty.

    .. method:: draw()

        Draw the layer's tiles, if it is visible.


.. class:: TileGroup

    A group of layers made in Tiled, from :attr:`TileMap.groups`. It works
    like one list of the tiles in all its layers, including the layers in
    groups inside it, so you can use ``player.collidelist(walls)``,
    ``walls[i]``, ``walls.pop(i)``, ``walls.remove(tile)``,
    ``for tile in walls``, ``len(walls)`` and ``walls + ground``. Removing a
    tile takes it out of its own layer.

    .. attribute:: name

        The group's name in Tiled.

    .. attribute:: layers

        A list of the layers in the group, including those in groups inside
        it, in the order they are drawn.

    .. attribute:: visible

        Whether the group's layers are drawn. This starts as it was in Tiled.
        Each layer's own ``visible`` still counts too.

    .. method:: clear()

        Remove every tile from every layer in the group.

    .. method:: get_tile(col, row)

        Return the top tile in a square, from any layer in the group: the one
        drawn last. ``None`` if the square is empty in every layer.

    .. method:: draw()

        Draw the group's layers in order, if the group is visible.

    A group has no ``set_tile()`` or ``remove_tile()``, because each of its
    layers can have its own tile in a square. Use the layer instead, like
    ``level['walls'].set_tile(col, row, tile)``.


.. class:: Tile

    One tile of a layer. Each tile is an :ref:`Actor <actor>`.

    .. attribute:: map_col
                   map_row

        The square of the map the tile is in. To move a tile to another
        square, use :meth:`TileLayer.set_tile`.

    .. attribute:: tile_col
                   tile_row

        Which image of the tileset the tile shows. To change it, use
        :meth:`set_tile_image`.

    These four can be read but not assigned, because the layer keeps track of
    where each tile is.

    .. attribute:: properties

        The custom properties given to this kind of tile in Tiled. Every tile
        of a kind shares them, so they can't be changed. To give one tile its
        own information, set an attribute on it instead, e.g.
        ``tile.health = 3``.

    .. attribute:: tile_gid

        The tile's number in Tiled, counting across every tileset in the map.

    .. method:: set_tile_image(tile_col, tile_row)

        Change the tile to show another image from the same tileset.

    .. method:: copy(map_col=None, map_row=None)

        Return a new tile like this one that isn't in any layer.


.. _game:

Game State
----------

The ``game`` object keeps track of things most games need, such as the score,
the level, and whether the player has won or lost. It saves you from writing
lots of ``global`` variables, and it can restart the game for you.

::

    def update():
        if game.state != 'playing':
            return

        if player.colliderect(coin):
            game.add_score(10)
        if player.colliderect(enemy):
            game.lose(restart_after=3)

    def draw():
        screen.clear()
        player.draw()
        screen.draw.text(f'Score: {game.score}', (10, 10))
        if game.state == 'lost':
            screen.draw.text('Game over!', center=(WIDTH / 2, HEIGHT / 2))

``game`` updates its ``timer`` and ``frame_count`` each frame by itself.
Everything else changes only when your code changes it. For example, pausing
the game doesn't stop ``update()`` being called, so check ``game.state`` in
``update()`` to decide what should still move.

You can store your own values on ``game`` too, such as ``game.lives = 3``.

.. class:: Game

    .. attribute:: state

        One of ``'playing'``, ``'paused'``, ``'won'``, ``'lost'`` or
        ``'over'``. It starts as ``'playing'``.

    .. attribute:: score

        Starts at ``0``.

    .. attribute:: level

        Starts at ``1``.

    .. attribute:: timer

        Seconds spent in the ``'playing'`` state. It doesn't count while the
        game is paused or over.

    .. attribute:: frame_count

        How many frames have run.

    .. method:: add_score(points)

        Add ``points`` to the score.

    .. method:: next_level()

        Add 1 to the level.

    .. method:: pause()

        Change from ``'playing'`` to ``'paused'``. While the game is paused,
        :ref:`clock <clock>` timers, :func:`animate` and Sprite animations
        wait, and carry on from where they were after ``resume()``. Your
        ``update()`` still runs, so check ``game.state`` there, and resume
        the game from something like a key press rather than a clock timer.

    .. method:: resume()

        Change from ``'paused'`` back to ``'playing'``.

    .. method:: win(restart_after=None, clear_clock='immediate')
                lose(restart_after=None, clear_clock='immediate')
                over(restart_after=None, clear_clock='immediate')

        End the game, changing the state to ``'won'``, ``'lost'`` or
        ``'over'``. This does nothing if the game has already ended, so it is
        safe to call every frame. It also ends a paused game.

        :param restart_after: If given, restart the game after this many
                              seconds.
        :param clear_clock: When to cancel everything scheduled with
                            :ref:`clock <clock>`, so that timers from the
                            finished game don't keep firing: ``'immediate'``
                            (now), ``'on_restart'`` (when the game restarts)
                            or ``'never'``.

    .. method:: restart(delay=0, clear_clock='immediate')

        Start the game again, after ``delay`` seconds if given. This resets
        ``state``, ``score``, ``level``, ``timer`` and ``frame_count``, then
        calls your :func:`start` function.

        ``clear_clock`` works the same as for ``win()``.

    .. method:: reset()

        Set ``state``, ``score``, ``level``, ``timer`` and ``frame_count``
        back to their starting values, without calling ``start()``.

.. tip::

    ``restart()`` only resets the values above. Set up everything else, such
    as your own variables, actor positions, ``game.lives`` and timers from
    :ref:`clock <clock>`, in a :func:`start` function, so that it is set up
    again on every restart::

        def start():
            global coins
            coins = []
            game.lives = 3
            player.pos = (100, 100)
            clock.schedule_interval(add_coin, 2.0)

    Ending or restarting the game cancels everything scheduled with ``clock``
    (unless ``clear_clock`` says otherwise), so a timer set up at the top of
    your program would stop after the first game.

When you call ``restart()`` or ``win()`` with a delay, call it from inside a
function such as ``update()``. The game must already be running for the delay
to work.


Quitting the Game
-----------------

.. function:: exit()

    Close the game window and stop the game. Any sounds that are still
    playing get up to a second to finish first::

        def on_key_down(key):
            if key == keys.ESCAPE:
                exit()

Players can also quit with Ctrl+Q (⌘+Q on a Mac), or by closing the window.


The Keyboard
------------

You probably noticed that we used the ``keyboard`` in the above code.
If you'd like to know what keys are pressed on the keyboard, you can query the
attributes of the ``keyboard`` builtin. If, say, the left arrow is held down,
then ``keyboard.left`` will be ``True``, otherwise it will be ``False``.

There are attributes for every key; some examples::

    keyboard.a  # The 'A' key
    keyboard.left  # The left arrow key
    keyboard.rshift  # The right shift key
    keyboard.kp0  # The '0' key on the keypad
    keyboard.k_0  # The main '0' key

The full set of key constants is given in the
:ref:`Buttons and Keys <buttons-and-keys>` documentation, but the attributes are lowercase, because these are variables
not constants.

Uppercase and prefixed attribute names (eg. ``keyboard.LEFT`` or
``keyboard.K_a``) also work, but lowercase names are recommended.

.. _`Buttons and Keys`: hooks.html#buttons-and-keys

.. versionadded:: 1.1

    You can now also query the state of the keys using the keyboard constants
    themselves::

        keyboard[keys.A]  # True if the 'A' key is pressed
        keyboard[keys.SPACE]  # True if the space bar is pressed


Animations
----------

You can animate most things in pygame using the builtin ``animate()``. For
example, to move an :ref:`Actor <actor>` from its current position on the
screen to the position ``(100, 100)``::

    animate(alien, pos=(100, 100))

.. function:: animate(object, tween='linear', duration=1, on_finished=None, **targets)

    Animate the attributes on object from their current value to that
    specified in the targets keywords.

    :param tween: The type of *tweening* to use.
    :param duration: The duration of the animation, in seconds.
    :param on_finished: Function called when the animation finishes.
    :param targets: The target values for the attributes to animate.

The tween argument can be one of the following:

+--------------------+------------------------------------------------------+----------------------------------------+
| 'linear'           | Animate at a constant speed from start to finish     | .. image:: images/linear.png           |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'accelerate'       | Start slower and accelerate to finish                | .. image:: images/accelerate.png       |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'decelerate'       | Start fast and decelerate to finish                  | .. image:: images/decelerate.png       |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'accel_decel'      | Accelerate to mid point and decelerate to finish     | .. image:: images/accel_decel.png      |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'in_elastic'       | Give a little wobble at the end                      | .. image:: images/in_elastic.png       |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'out_elastic'      | Have a little wobble at the start                    | .. image:: images/out_elastic.png      |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'in_out_elastic'   | Have a wobble at both ends                           | .. image:: images/in_out_elastic.png   |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'bounce_end'       | Accelerate to the finish and bounce there            | .. image:: images/bounce_end.png       |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'bounce_start'     | Bounce at the start                                  | .. image:: images/bounce_start.png     |
+--------------------+------------------------------------------------------+----------------------------------------+
| 'bounce_start_end' | Bounce at both ends                                  | .. image:: images/bounce_start_end.png |
+--------------------+------------------------------------------------------+----------------------------------------+

The ``animate()`` function returns an ``Animation`` instance:

.. class:: Animation

    .. method:: stop(complete=False)

        Stop the animation, optionally completing the transition to the final
        property values.

        :param complete: Set the animated attribute to the target value.

    .. attribute:: running

        This will be True if the animation is running. It will be False
        when the duration has run or the ``stop()`` method was called before
        then.

    .. attribute:: on_finished

        You may set this attribute to a function which will be called
        when the animation duration runs out. The ``on_finished`` argument
        to ``animate()`` also sets this attribute. It is not called when
        ``stop()`` is called. This function takes no arguments.


Tone Generator
--------------

.. versionadded:: 1.2

Pygame Zero can play tones using a built-in synthesizer.

.. function:: tone.play(pitch, duration, waveform='sin', volume=0.8)

    Play a note at the given pitch for the given duration.

    Duration is in seconds, up to a maximum of 4 seconds.

    The `waveform` changes the sound of the note. It can be ``'sin'`` (a pure,
    soft tone), ``'square'``, ``'saw'`` or ``'triangle'``. `volume` is from 0
    (silent) to 1 (loudest). For example::

        tone.play('A3', 0.5, 'square', 0.5)
        tone.play('A3', 0.5, waveform='square', volume=0.5)   # the same

    The `pitch` can be specified as a number in which case it is the frequency
    of the note in hertz.

    Alternatively, the pitch can be specified as a string representing a note
    name and octave. For example:

    * ``'E4'`` would be E in octave 4.
    * ``'A#5'`` would be A-sharp in octave 5.
    * ``'Bb3'`` would be B-flat in octave 3.

Creating notes, particularly long notes, takes time - up to several
milliseconds. You can create your notes ahead of time so that this doesn't slow
your game down while it is running:

.. function:: tone.create(pitch, duration, waveform='sin', volume=0.8)

    Create and return a Sound object.

    The arguments are as for play(), above.

This could be used in a Pygame Zero program like this::

    beep = tone.create('A3', 0.5)

    def on_mouse_down():
        beep.play()


.. _data-storage:

Data Storage
------------

The ``storage`` object behaves just like a Python dictionary but its contents
are preserved across game sessions: it is saved automatically when the game
ends, and loaded again when it next starts. The values you assign to storage will be
saved as JSON_, which means you can only store certain types of objects in it:
``list``/``tuple``, ``dict``, ``str``, ``float``/``int``, ``bool``, and
``None``.

.. _JSON: https://en.wikipedia.org/wiki/JSON

The ``storage`` for a game is initially empty. Your code will need to handle
the case that values are loaded as well as the case that no values are found.

A tip is to use ``setdefault()``, which inserts a default if there is no value
for the key, but does nothing if there is.

For example, we could write::

    storage.setdefault('highscore', 0)

After this line is executed, ``storage['highscore']`` will contain a value -
``0`` if there was no value loaded, or the loaded value otherwise. You could
add all of your ``setdefault`` lines towards the top of your game, before
anything else looks at ``storage``::

    storage.setdefault('level', 1)
    storage.setdefault('player_name', 'Anonymous')
    storage.setdefault('inventory', [])

Now, during gameplay we can update some values::

    if player.colliderect(mushroom):
        score += 5
        if score > storage['highscore']:
            storage['highscore'] = score

You can read them back at any time::

    def draw():
        ...
        screen.draw.text(f"Highscore: {storage['highscore']}", ...)

...and of course, they'll be preserved when the game next launches.

These are some of the most useful methods of ``storage``:

.. class:: Storage(dict)

    .. method:: storage[key] = value

        Set a value in the storage.

    .. method:: storage[key]

        Get a value from the storage. Raise KeyError if there is no such key
        in the storage.

    .. method:: setdefault(key, default)

        Insert a default value into the storage, only if no value already
        exists for this key.

    .. method:: get(key, default=None)

        Get a value from the storage. If there is no such key, return default,
        or None if no default was given.

    .. method:: clear()

        Remove all stored values. Use this if you get into a bad state.

    .. method:: save()

        Saves the data to disk now. You don't usually need to call this, as
        storage is saved when the game ends, but saving straight away (say,
        after a new high score) means it isn't lost if the computer crashes.
        It is also useful before using ``load()`` to reload a checkpoint.

    .. method:: load()

        Reload the contents of the storage with data from the save file. This
        will replace any existing data in the storage.

    .. attribute:: path

        The actual path to which the save data will be written.


.. caution::

    As you make changes to your game, ``storage`` could contain values that
    don't work with your current code. You can either check for this, or call
    ``.clear()`` to remove all old values, or delete the save game file.


.. tip::

    Remember to check that your game still works if the storage is empty!
