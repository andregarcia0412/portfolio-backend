# Midnight Magic

## Quick facts

- **What it is:** a pinball game written in Java, a remake of the classic Atari 2600 game Midnight Magic.
- **Context:** coursework for the Object-Oriented Programming (Programação Orientada a Objetos) course.
- **Author:** André Paiva Garcia and Arthur Arruda Mourão
- **Started:** December 2025.
- **Main technologies:** Java and Java Swing. No external libraries; the physics and vector math were written by hand.
- **Repository:** https://github.com/andregarcia0412/MidnightMagic

## Summary

Midnight Magic is a desktop pinball game. The player launches the ball, controls the flippers to keep it in play, and scores points by hitting the table's elements. The game has a start menu, a score, lives, pause, and a persistent **top-10 ranking** saved to a file.

The project was built to practise object-oriented design: every object on the table is part of a class hierarchy, and the game engine (game loop, rendering, collisions, physics, input and persistence) was implemented from scratch on top of Swing. The code identifiers and the README are in Portuguese (for example `Bola` = ball, `Jogo` = game, `Cenario` = scene).

## Controls

- **Down arrow:** charge and release the shooter (launch the ball) and activate both flippers.
- **Left / Right arrows:** move the left or right flipper.
- **Space / Enter:** start or pause.
- **Esc:** back to the menu.

Goal: score as many points as possible while keeping the ball in play for as long as possible.

## How it works

The code is organised in layers:

### 1. Game loop and window

The `Jogo` class is the main window (a Swing `JFrame`) and the entry point. It runs a fixed-step game loop: at each tick it clears an off-screen image, processes start/pause/back keys, updates the active scene, draws it, and copies the image to the screen (manual double buffering, which avoids flickering).

### 2. Scenes

An abstract scene class (`CenarioPadrao`) defines load, unload, update and draw. There are two concrete scenes: the start menu and the pinball table. The game switches between them when the player presses the start or back keys.

### 3. Game elements (OOP hierarchy)

An abstract base class, `Elemento`, represents everything drawn on the table: position, size, velocity, an active flag and an image or colour. Subclasses include the ball (`Bola`), the flippers (`Flipper`), the bumpers (`Bumper`), the shooter lane (`ShooterLane`) and a family of polygon-shaped obstacles. The scene keeps all elements in a single list and updates, draws and checks collisions for each of them.

Scoring elements:

- **Breakable polygons** — disappear when hit and give 50 points.
- **White lines** — bonus targets worth 200 points.
- **Bumpers** — round elements that bounce the ball away with extra energy.
- **Stop polygons** — zones that slow down or redirect the ball.

### 4. Collision detection and physics

- The table is irregular, so obstacles are modelled as polygons (AWT `Polygon`). Bumpers use circle-to-circle collision.
- Collision uses **two phases**: a cheap bounding-box check first, then a precise check that tests whether the ball's centre is inside the polygon **and** whether the ball's path during the tick crosses any edge of the polygon. The path test prevents "tunnelling" (a fast ball passing through a thin wall in one frame).
- The bounce direction uses the normal of the nearest edge, and the velocity is reflected with the formula **R = V − 2(V·N)N**, then multiplied by a restitution factor. Walls absorb energy (factor around 0.8), while flippers (3.0) and bumpers (1.05) launch the ball harder than it arrived.
- Flippers rotate their polygon around a pivot point with a 2D rotation matrix.
- Every tick the ball receives gravity, its speed is limited to a minimum and maximum, and its position is updated.

### 5. Input

Swing's keyboard listener writes the state of each key into an array, and the game elements read it through an `Input` facade (for example "is the left flipper active?"). The shooter uses edge detection: it fires once when the player releases the key after charging, not continuously.

### 6. Ranking and audio

- The ranking is stored in a text file (`points.txt`) with one `name;points` line per player. It is loaded when the game starts, sorted in descending order of points, shown as a top-10 window, and written back when the game ends.
- Player names cannot contain the `;` character, because it is the file's separator.
- Sound effects play when the ball hits elements.

## How to run

Clone the repository, open it in a Java IDE (IntelliJ, Eclipse or VS Code), and compile and run the `Jogo` class. Run it from the project root so the ranking file is found.

## Skills demonstrated

Object-oriented programming in Java (inheritance, polymorphism, abstract classes), game loop design, 2D rendering with Swing, collision detection with polygons, basic game physics and vector math, keyboard input handling, and simple file persistence.

## Links

- Repository: https://github.com/andregarcia0412/MidnightMagic
