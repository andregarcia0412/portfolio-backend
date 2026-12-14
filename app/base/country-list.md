# CountryList

## Quick facts

- **What it is:** a native Android app that lists every country in the world, filters them by continent and shows a detail page for each one, using the REST Countries API.
- **Author:** André Paiva Garcia — developed solo.
- **Context:** university coursework.
- **Started:** May 2026 (updated to REST Countries API v5 in June 2026).
- **Type:** Android mobile application.
- **Main technologies:** Kotlin 2.2, Jetpack Compose, Material 3, Retrofit 3, OkHttp, Gson, Coil 3, Navigation Compose (type-safe routes with kotlinx.serialization), ViewModel, Kotlin coroutines and StateFlow, Gradle with a version catalog.
- **Repository:** https://github.com/andregarcia0412/CountryList

## Summary

CountryList has two screens. The **list screen** shows a card for each country with its flag, common name, capital and population (in a compact format such as "214.3M"), and a dropdown to filter by continent (Africa, Antarctica, Asia, Europe, North America, Oceania, South America, or All). Tapping a card opens the **detail screen**, with a large flag, the common and official names, continent, capital, population, area, currency and language.

The app is written entirely in **Kotlin** with **Jetpack Compose** and follows the **MVVM** pattern, with separate data, domain and UI layers. Data comes from the **REST Countries API v5**, which requires an API key.

## Features

- Full list of countries with flag images, loaded from the API.
- Filter by continent through a Material 3 dropdown, applied instantly without new network requests.
- Detail screen per country with formatted numbers (compact population, area with thousands separators, currencies with their symbols).
- Loading indicator while data is fetched.
- Error dialog with a "Try Again" button when the API cannot be reached.
- Back navigation from the detail screen, edge-to-edge dark design.

## How it works

### Architecture (MVVM, layered)

- **Data layer:** a Retrofit service interface for the two endpoints (country list and country detail by name), a function that builds the OkHttp/Retrofit client, and a repository implementation.
- **Domain layer:** a `CountryRepository` interface and Kotlin data classes for countries, names, flags, codes, capitals, currencies, languages and area.
- **UI layer:** one ViewModel and one state class per screen, the Compose screens, reusable components (country card, info card, top bar, loading indicator, error dialog) and the theme.
- ViewModels depend on the repository interface, which receives a default implementation through its constructor, so a test could pass a fake.

### Talking to the API

- Calls are Kotlin `suspend` functions made from the ViewModel's coroutine scope.
- An **OkHttp interceptor** adds the API key as a Bearer token to every request. The key is read from the developer's `local.properties` file at build time and exposed through `BuildConfig`, so it is never committed to the repository.
- Each request asks only for the fields its screen needs, through the API's `response_fields` parameter, to keep responses small.
- The list is loaded with **offset pagination**: pages of 100 countries are requested until a page comes back smaller than the limit, and the results are combined.
- API v5 wraps results in a `data` object, so the app reads it as generic JSON elements and converts each item into its data class with Gson.
- If the API does not return a PNG flag URL, the app builds one from the country's two-letter ISO code.

### State management

- Each screen has a single immutable **state object** (loading flag, data, selected continent, dropdown state, error message) held in a `StateFlow` inside the ViewModel and collected by the screen. Updates create a new copy of the state.
- The filtered list shown on screen is a **computed property** of the state, derived from the full list and the selected continent, so it can never get out of sync.
- Errors are turned into a message in the state, which the screen shows as a dialog with a retry action.

### Navigation

Navigation uses **type-safe routes**: the list screen is a serializable `object` and the detail screen is a serializable `data class` that carries the country name, so arguments are checked at compile time.

### Images

Flags are loaded with **Coil 3**. The app provides a single shared image loader for the whole application, built on OkHttp with the same authentication interceptor.

## Skills demonstrated

Native Android development with Kotlin, declarative UI with Jetpack Compose and Material 3, the MVVM pattern with ViewModel and StateFlow, Kotlin coroutines, consuming a REST API with Retrofit and OkHttp interceptors, pagination, JSON parsing with Gson, image loading with Coil, type-safe navigation, keeping API keys out of version control with Gradle `BuildConfig` fields, and adapting an app to a new API version.

## Links

- Repository: https://github.com/andregarcia0412/CountryList
