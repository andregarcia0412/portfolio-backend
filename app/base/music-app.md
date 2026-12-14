# Music App

## Quick facts

- **What it is:** a console (terminal) application in Java that simulates a small music social network, with playlists, navigation between tracks and an activity feed.
- **Context:** final assessment (AV3) of the Data Structures (Estruturas de Dados) course.
- **Author:** André Paiva Garcia — developed solo.
- **Started:** May 2026.
- **Main technologies:** Java only — no frameworks, no external libraries and no build tool. Data is saved in CSV files.
- **Highlights:** every data structure was implemented from scratch (no `java.util` collections), and the code follows hexagonal architecture (ports and adapters) with Clean Architecture principles.
- **Repository:** https://github.com/andregarcia0412/MusicApp

## Summary

Music App lets a user create an account, log in, create playlists, add songs to them, "play" the current song and move to the next or previous track, and see a social feed with the activity of all users.

What makes the project more than a simple CRUD exercise:

1. **Hand-written data structures.** The project does not use `ArrayList`, `HashMap`, `LinkedList` or any other Java collection. The `shared/datastructures` package contains custom implementations of a binary search tree, a hash table, a queue, a doubly linked list and a dynamic array.
2. **Hexagonal architecture.** The business rules and use cases do not know anything about the terminal interface, the CSV files or which data structure stores the data. Everything is connected through interfaces.

## Features

### Authentication

- Sign up with username, email and password (valid email format, password with at least 6 characters, no `;` in any field).
- Log in with email and password, log out, and exit (which saves the data).

### Home menu (after login)

- Create a playlist (this also publishes a post in the feed).
- List your playlists.
- Open a playlist by title.
- Remove a playlist.
- View the feed with the activity of all users.

### Inside a playlist

- Add a song (name, artist and duration in seconds).
- List the songs.
- Play the current song.
- Go to the next or previous song.
- Remove the current song.

Errors appear in red and success messages in green. Trying to go past the last song or before the first one, or acting on an empty playlist, shows a friendly message.

## How it works

### Request flow

```
Main (terminal menu, input adapter)
  → Controller   validates the input and raises errors (BadRequest, Conflict, NotFound, Unauthorized)
  → Service      orchestrates the use cases and converts entities to DTOs
  → UseCase      one business rule per file, with a single execute(...) method
  → Repository   output port that talks to the data structures
  → Custom data structure + CsvProvider (persistence)
```

### Architecture principles

- **Dependency inversion:** each layer depends on an interface, never on a concrete class (`IUserRepository`, `IPlaylistService`, `ICsvProvider`, ...).
- **Isolated use cases:** every business operation lives in its own file with one `execute` method; a service only composes use cases.
- **Organised by feature:** the code is split into `user`, `playlist` and `feed` modules, each with its entities, DTOs, use cases, interfaces and adapters.
- **DTOs as the boundary:** entities never reach the controller. Input uses `CreateXDto` / `UpdateXDto` and output uses `ReturnXDto` (Java records).
- **Composition root:** the `App` class is the only place that creates concrete classes and wires the application, including choosing which data structure each repository uses. Replacing a structure is a one-line change.

### Which data structure is used where, and why

| Data structure | Used by | Why |
|---|---|---|
| Binary search tree | User repository | Find a user by UUID and by email in O(log n). The repository keeps two trees indexed by different keys and keeps them in sync on every write. |
| Hash table (separate chaining) | Playlist and music repositories | O(1) access by id and by owner id. Collisions are resolved with linked lists in each bucket. |
| Queue | Feed (posts) | The feed is naturally first-in, first-out: posts enter at the end and are listed in order of arrival. |
| Doubly linked list | Playlist track menu | Holds a "current song" cursor with `current()`, `next()` and `previous()`, which models "now playing" navigation. |
| Dynamic array (static list) | General use | Resizable list used as the default return type of queries and as the row container for CSV files. Has stream-style helpers (`filter`, `map`, `findFirst`). |

The choice of structure follows how each repository is accessed: point lookup, lookup by two keys, FIFO order or cursor navigation.

### Persistence in CSV files

- Data is stored in CSV files in the `data/` folder (users, playlists, musics and posts), one entity per line, with fields separated by `;`.
- When the application starts, every repository loads its CSV file and rebuilds its data structure in memory.
- When the application exits, a JVM shutdown hook saves the content of every structure back to its file.
- Each entity knows how to convert itself to and from a CSV line (`toCsv()` and `fromCsv(...)`).

## How to run

Requires a JDK. From the project root:

```bash
find src -name "*.java" > sources.txt
javac -d out/production/AV3EstruturasDeDados @sources.txt && rm sources.txt
java -cp out/production/AV3EstruturasDeDados Main
```

Or open the project in IntelliJ IDEA and run the `Main` class.

## Skills demonstrated

Implementing data structures from scratch (BST, hash table, queue, doubly linked list, dynamic array), choosing data structures by access pattern, hexagonal / Clean Architecture, dependency inversion and a composition root, DTOs, file persistence, and building a menu-driven terminal application in Java.

## Links

- Repository: https://github.com/andregarcia0412/MusicApp
