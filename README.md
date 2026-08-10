# Django Image Gallery Application

A lightweight Django image gallery application integrating with [PicSUM:DEV](https://picsum.dev/).

The application dynamically generates image URLs through backend logic and supports configurable image size, grayscale, blur, pagination, caching, retries, and stale-cache fallback.

The application is fully containerized with Docker and does not require additional external services.

---

## Features

* Responsive image gallery
* Configurable images per page
* Pagination with URL-driven state
* Named image sizes
* Grayscale transformation
* Blur transformation with intensity `0-10`
* Combination of grayscale and blur
* Image detail page
* Transformation-aware image URLs
* Backend URL generation
* Django URL reversing for internal routes
* Application-level image caching
* Stale-cache fallback when PicSUM is unavailable
* HTTP timeout and retry handling
* User-facing validation errors
* Health endpoint
* Structured logging
* Automated tests
* Docker and Docker Compose support

---

# Prerequisites

For local development:

* Python 3.9+
* pip

For containerized execution:

* Docker
* Docker Compose

The application currently targets Python 3.9 to match the development environment.

No database, Redis, or other external service is required.

---

# Build and Run with Docker

Build the application:

```bash
docker compose build
```

Start the application:

```bash
docker compose up
```

The application will be available at:

```text
http://localhost:8000/
```

Health check:

```text
http://localhost:8000/health/
```

The Docker setup exposes the Django application and provides a health check suitable for container monitoring.

To stop the application:

```bash
docker compose down
```

---

# Local Development

Create a virtual environment:

```bash
python3.9 -m venv .venv
```

Activate it.

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run migrations if required:

```bash
python manage.py migrate
```

Run the development server:

```bash
python manage.py runserver
```

Then open:

```text
http://localhost:8000/
```

---

# Application Endpoints

## Gallery

```text
GET /
```

Displays the image gallery.

### Query parameters

| Parameter   | Description                       | Example          |
| ----------- | --------------------------------- | ---------------- |
| `page`      | Gallery page number               | `page=2`         |
| `count`     | Number of images per page, `1-50` | `count=10`       |
| `size`      | Image size                        | `size=medium`    |
| `grayscale` | Enable grayscale                  | `grayscale=true` |
| `blur`      | Blur intensity, `0-10`            | `blur=5`         |

Example:

```text
/?page=2&count=10&size=medium&grayscale=true&blur=5
```

The default image count is 10.

Pagination follows deterministic image IDs:

```text
Page 1 → images 1-10
Page 2 → images 11-20
Page 3 → images 21-30
```

Because PicSUM:DEV does not provide a list endpoint for image metadata, each gallery page is composed from multiple direct image requests.

---

## Image Endpoint

```text
GET /images/<image_key>/
```

Returns the generated image.

Example:

```text
/images/27/?size=medium&grayscale=true&blur=5
```

Supported parameters are the same transformation parameters used by the gallery.

Invalid transformation parameters return an HTTP `400 Bad Request`.

The endpoint returns the upstream image content with its appropriate content type.

If the upstream service fails and a stale cached copy exists, the cached image is returned instead.

If neither the upstream service nor a cached fallback is available, the request is treated as unavailable rather than exposing a raw exception.

---

## Image Detail

```text
GET /images/<image_key>/detail/
```

Displays:

* image
* image identifier
* selected size
* image dimensions
* grayscale state
* blur value
* link back to the gallery

The back link preserves the gallery's current pagination and transformation parameters.

---

## Health

```text
GET /health/
```

Used by Docker and suitable for application health monitoring.

---

# Architecture

The application follows a layered architecture.

```text
                    Django Views
                         |
                         v
                  Application Services
                         |
             +-----------+-----------+
             |                       |
             v                       v
       URL / Query Builders    Transformation Logic
             |
             v
                       PicsumClient
                      /           \
                     v             v
                ImageCache      HTTPClient
                                    |
                                    v
                               PicSUM:DEV
```

The main responsibility boundaries are:

```text
views/
    HTTP request/response handling

services/
    Application-level orchestration and URL construction

clients/
    PicSUM-specific integration

infrastructure/
    HTTP and caching implementations

transformations/
    Image transformation options and dimension logic

validators/
    Validation of user-controlled parameters

templates/
    Presentation only
```

This separation prevents provider-specific API logic from leaking into views or templates.

---

# Service Layer

The application uses services to keep views thin and testable.

For example, image URL generation is centralized through `ImageURLBuilder`.

The view can simply request:

```python
image.url = url_builder.build_image_url(
    image.image_key,
    options,
)
```

The template does not construct image URLs.

This keeps URL construction in one place and makes changes to the internal URL structure less invasive.

---

# PicSUM Integration

`PicsumClient` is the application boundary around PicSUM:DEV.

It is responsible for:

* building PicSUM URLs
* requesting images
* checking the cache
* storing successful responses
* storing stale fallback copies
* returning stale data when upstream requests fail

The rest of the application does not need to know how PicSUM URLs are constructed.

This also makes replacing PicSUM with another image provider possible with minimal changes.

---

# Image Options

Image behavior is represented using an `ImageOptions` object.

Supported options include:

```text
size
grayscale
blur
```

Validation is centralized through the image options/validation service layer.

Constrained values use allow-lists and range validation.

Examples:

```text
size:
    small
    medium
    large

blur:
    0-10

grayscale:
    true / false
```

Invalid values are rejected rather than passed directly to the upstream provider.

---

# URL Generation

There are two important URL-generation responsibilities.

## Image URLs

`ImageURLBuilder` generates application image URLs and includes the active transformation parameters.

Example:

```text
/images/27/?size=medium&grayscale=true&blur=5
```

## Pagination URLs

`GalleryQueryBuilder` generates pagination URLs and preserves the active gallery state.

It uses `urllib.parse.urlencode()` so query parameters are safely encoded.

Example:

```text
?page=3&count=10&size=medium&grayscale=true&blur=5
```

This prevents pagination from accidentally resetting the user's selected options.

---

# Caching Strategy

Downloaded image responses are cached using Django's cache framework.

The cache key contains all output-affecting parameters.

Conceptually:

```python
{
    "image_id": image_key,
    "width": width,
    "height": height,
    "grayscale": grayscale,
    "blur": blur,
}
```

The key is serialized and hashed to produce a deterministic cache key.

This ensures that different image configurations do not share the wrong cached response.

For example:

```text
image 10 + medium
```

and:

```text
image 10 + medium + grayscale
```

produce different cache entries.

---

# Stale Cache / Fallback

Two cache lifetimes are used:

```text
Normal cache
    ↓
CACHE_TTL

Fallback cache
    ↓
STALE_CACHE_TTL
```

The normal cache is used for regular repeated requests.

A successful upstream response is also stored as a stale fallback.

If PicSUM becomes unavailable:

```text
Request
   |
   v
Normal cache
   |
   | miss
   v
PicSUM
   |
   | failure
   v
Fallback cache
   |
   +---- hit → return stale image
   |
   +---- miss → image unavailable
```

This allows previously successful images to remain available during temporary upstream outages.

---

# HTTP Resilience

External requests are isolated behind `HTTPClient`.

The client provides:

* request timeout
* retry handling
* exponential backoff
* handling of upstream `5xx` responses
* handling of other non-success responses
* logging of upstream requests and failures

Retries are implemented using Tenacity.

The timeout and retry configuration is environment-driven.

---

# Error Handling

The application explicitly handles several error conditions.

## Invalid parameters

Invalid size, blur, grayscale, page, or count values are validated rather than passed directly to the provider.

For image-serving requests, invalid transformation parameters result in:

```text
HTTP 400 Bad Request
```

For user-facing gallery controls, validation errors can be communicated through Django's message framework with safe fallback values where appropriate.

---

## Upstream timeout

External requests have a configured timeout.

Transient failures are retried with exponential backoff.

---

## Upstream non-success response

Non-success upstream responses are logged and handled without exposing raw provider errors to the user.

---

## Cached fallback

If the upstream service is unavailable, a previously cached image can be returned.

---

## No fallback available

If both the upstream request and fallback cache fail, the image is represented as unavailable rather than causing an unhandled application exception.

---

# Configuration

Application behavior is controlled through Django settings and environment variables where appropriate.

Important configuration includes:

```text
DEFAULT_IMAGE_SIZE
DEFAULT_IMAGE_COUNT
CACHE_TTL
STALE_CACHE_TTL
PICSUM_TIMEOUT
PICSUM_MAX_RETRIES
```

This avoids hardcoding operational values into application logic.

---

# User Interface

The UI is intentionally lightweight and server-rendered.

The gallery provides:

* configurable image count
* size selection
* blur selection
* grayscale selection
* apply controls
* responsive image grid
* pagination controls
* image detail navigation

CSS is separated by responsibility:

```text
static/gallery/css/
├── base.css
├── gallery.css
└── detail.css
```

This keeps global styling separate from gallery and detail-page styling.

Images use browser-native lazy loading:

```html
loading="lazy"
```

This allows the browser to defer images that are not immediately needed.

The gallery therefore avoids blocking the user with a global loading overlay while images are being downloaded.

---

# State Model

The gallery uses **URL-driven state** rather than server-side session state.

The active gallery configuration is represented through query parameters:

```text
page
count
size
grayscale
blur
```

For example:

```text
/?page=27&count=10&size=medium&grayscale=true&blur=5
```

### Why URL-driven state?

This provides several benefits:

* pages can be bookmarked
* browser back/forward works naturally
* pagination state is shareable
* transformations are reproducible
* the server remains stateless with respect to gallery navigation
* no session storage is required

The detail page preserves this state through its back URL.

---

# Testing

Automated tests cover the main application and infrastructure behavior.

The test suite includes coverage for areas such as:

* image transformation validation
* image options
* service behavior
* PicSUM client integration
* HTTP client behavior
* cache key generation
* normal cache hits/misses
* fallback cache behavior
* upstream failure handling
* image endpoint behavior
* validation error responses

External PicSUM calls are mocked/stubbed during tests.

This keeps the test suite deterministic and avoids making real network requests.

---

# Running Tests

Run the complete test suite:

```bash
python manage.py test
```

Run tests with coverage:

```bash
coverage run manage.py test
coverage report
```

For an HTML coverage report:

```bash
coverage html
```

Then open:

```text
htmlcov/index.html
```

### Current coverage

```text
Coverage: 90%
```

---

# Test Scope

## Covered

The automated tests focus on application behavior and boundaries that can fail independently:

* validation
* transformation logic
* service behavior
* URL construction
* cache behavior
* HTTP behavior
* retry behavior
* fallback behavior
* image endpoint behavior

## Intentionally out of scope

The tests do not attempt to test:

* Django's own template engine
* Django's URL resolver internals
* Requests library internals
* Tenacity internals
* PicSUM itself

The external provider is mocked because provider availability should not determine whether the application's tests pass.

---

# Logging and Observability

The application uses Python logging for operational visibility.

Important events include:

```text
upstream_request
cache hit
cache miss
cache_store
fallback_cache_hit
fallback_cache_miss
upstream_non_success
```

Fallback and failure paths include useful cache-key/context information.

When running in Docker, logs are available through:

```bash
docker compose logs
```

or:

```bash
docker compose logs -f
```

This allows upstream and caching behavior to be diagnosed without entering the container.

---

# Performance Strategy

The main performance strategy is avoiding repeated upstream image downloads.

For an equivalent request:

```text
First request
    ↓
cache miss
    ↓
PicSUM
    ↓
store result
```

A repeated request:

```text
Second request
    ↓
cache hit
    ↓
return cached content
```

The cache key includes image identity, dimensions, grayscale, and blur so equivalent outputs can be reused safely.

The main performance target is to make repeated requests significantly faster than uncached requests and reduce unnecessary upstream traffic.

# Concurrency Validation

Because the application is intentionally lightweight and does not introduce an external queue or distributed locking system, concurrency validation focuses on repeated equivalent requests.

The validation should verify:

1. Multiple requests for the same image/options produce the same cache key.
2. Subsequent requests can reuse the cached response.
3. Different transformations produce different cache keys.
4. The application remains stable under repeated concurrent requests.

A lightweight approach can use multiple concurrent HTTP requests against the Dockerized application and inspect application logs for cache hit/miss behavior.

The observed results should be documented here after the final validation run.

---

# Security and Validation

User-controlled query parameters are validated before being used.

Constrained values use explicit allow-lists or ranges.

Examples:

```text
size:
    small
    medium
    large

count:
    1-50

blur:
    0-10

page:
    positive integer
```

Query parameters are URL encoded when generated by the application.

Internal Django routes use URL reversing rather than hardcoded route construction.

---

# Assumptions

* PicSUM:DEV remains the upstream image provider.
* Image IDs can be generated sequentially for gallery pages.
* There is no reliable total-image-count endpoint available to the application.
* Gallery pagination therefore represents generated image ranges rather than pages derived from provider metadata.
* Cached image content is acceptable as a temporary fallback when the provider is unavailable.
* Image transformation parameters determine the resulting image representation and therefore belong in the cache key.

---

# Project Structure

```text
gallery/
├── clients/
│   └── picsum.py
│
├── infrastructure/
│   ├── cache.py
│   └── http_client.py
│
├── services/
│   ├── image_service.py
│   ├── url_builder.py
│   ├── query_builder.py
│   └── result.py
│
├── transformations/
│   ├── image.py
│   └── options.py
│
├── validators/
│   └── image.py
│
├── views/
│   ├── gallery.py
│   ├── image.py
│   ├── detail.py
│   └── health.py
│
├── templates/
│   └── gallery/
│       ├── base.html
│       ├── index.html
│       └── detail.html
│
└── static/
    └── gallery/
        ├── css/
        │   ├── base.css
        │   ├── gallery.css
        │   └── detail.css
        └── js/
            └── gallery.js
```
## API Contract

The application exposes the following HTTP endpoints.

### Gallery

**GET `/`**

Displays the paginated image gallery.

#### Query parameters

| Parameter   | Required | Description                                                      | Example  |
| ----------- | -------- | ---------------------------------------------------------------- | -------- |
| `page`      | No       | Page number. Defaults to `1`.                                    | `2`      |
| `count`     | No       | Number of images per page. Defaults to `10`.                     | `10`     |
| `size`      | No       | Image size. Supported values are `small`, `medium`, and `large`. | `medium` |
| `grayscale` | No       | Enables grayscale rendering when set to `true`.                  | `true`   |
| `blur`      | No       | Blur intensity from `1` to `10`.                                 | `5`      |

Example:

```text
/?page=2&count=10&size=medium&grayscale=true&blur=5
```

#### Behavior

* Page numbering starts at `1`.
* The default image count is `10`.
* The image count is configurable up to the configured maximum.
* Page navigation preserves the active image options.
* Invalid gallery parameters are validated and replaced with the appropriate default values.
* Validation errors are displayed to the user.
* Each gallery page is composed from multiple direct requests to the upstream image provider because no image-list endpoint is available.

---

### Image

**GET `/images/<image_key>/`**

Returns the generated image for the requested image identifier.

#### Query parameters

The following transformation parameters are supported:

| Parameter   | Description                                | Example  |
| ----------- | ------------------------------------------ | -------- |
| `size`      | Image size: `small`, `medium`, or `large`. | `medium` |
| `grayscale` | Enables grayscale rendering.               | `true`   |
| `blur`      | Blur intensity from `1` to `10`.           | `5`      |

Example:

```text
/images/27/?size=medium&grayscale=true&blur=5
```

#### Response

A successful request returns the image bytes with the appropriate image `Content-Type`.

Invalid transformation parameters result in an HTTP `400` response.

---

### Image Detail

**GET `/images/<image_key>/detail/`**

Displays the detail page for an individual image.

The same transformation parameters are supported:

```text
/images/27/detail/?size=medium&grayscale=true&blur=5
```

The detail page displays:

* Image identifier
* Image preview
* Selected image size and dimensions
* Grayscale state
* Blur value
* Back navigation to the gallery

The back navigation preserves the gallery's pagination and active options.

---

### Health Check

**GET `/health/`**

Provides a lightweight health endpoint for application/container health checks.

A successful response indicates that the Django application is running.

---

### Django Admin

**GET `/admin/`**

Provides access to the Django administration interface.

---

### Error and Resilience Behavior

| Condition                                      | Application behavior                                      |
| ---------------------------------------------- | --------------------------------------------------------- |
| Invalid page                                   | Page 1 is displayed with a validation message             |
| Invalid image count                            | Default image count is used with a validation message     |
| Invalid size                                   | Default image size is used with a validation message      |
| Invalid grayscale value                        | Default grayscale state is used with a validation message |
| Invalid blur                                   | Default blur value is used with a validation message      |
| Invalid image transformation on image endpoint | HTTP `400` response                                       |
| Upstream timeout/transient failure             | Request is retried with exponential backoff               |
| Upstream failure with cached fallback          | Previously cached image is returned                       |
| Upstream failure without cached fallback       | Image is reported as unavailable                          |
| Empty/failed gallery result                    | Gallery displays an appropriate unavailable/empty state   |
