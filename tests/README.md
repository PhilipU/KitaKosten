# KitaKosten Testing Guide

This directory contains test-related files for the KitaKosten website.

## Automated UI Testing with Playwright

The project includes automated UI tests using Playwright to verify that all districts can be clicked and the map functions correctly.

### Setup

First, install dependencies:

```bash
npm install
```

Then install Playwright browsers:

```bash
npx playwright install
```

### Running Tests

**Run all tests:**
```bash
npm test
```

**Run tests in UI mode (recommended for development):**
```bash
npm run test:ui
```

**Run tests in headed mode (see the browser):**
```bash
npm run test:headed
```

**Debug tests:**
```bash
npm run test:debug
```

### What is tested

The Playwright test suite ([tests/districts.spec.js](tests/districts.spec.js)) verifies:

- ✅ Map loads correctly with all districts
- ✅ Each of the 44 districts can be clicked individually
- ✅ Tooltip appears when hovering over districts
- ✅ Tooltip displays the correct district name
- ✅ Tooltip hides when mouse leaves district
- ✅ State border is visible
- ✅ Styling (pastel colors) is applied correctly

### Test Reports

After running tests, view the HTML report:

```bash
npx playwright show-report
```

## Manual Testing with Local Webserver

To test the website manually, you need to run a local webserver due to CORS restrictions when loading JSON files.

### Option 1: Python (Recommended)

If you have Python installed:

**Python 3:**
```bash
python -m http.server 8000
```

**Python 2:**
```bash
python -m SimpleHTTPServer 8000
```

Then open your browser and navigate to:
```
http://localhost:8000/html/index.html
```

### Option 2: Node.js

If you have Node.js installed, you can use `http-server`:

```bash
# Install globally (one time only)
npm install -g http-server

# Run the server
http-server -p 8000
```

Then open your browser and navigate to:
```
http://localhost:8000/html/index.html
```

### Option 3: VS Code Task

Use the pre-configured VS Code task:
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type "Tasks: Run Task"
3. Select "Start Local Webserver"

Or use Terminal menu: **Terminal > Run Task... > Start Local Webserver**

### Option 4: Visual Studio Code Live Server Extension

1. Install the "Live Server" extension in VS Code
2. Right-click on `html/index.html`
3. Select "Open with Live Server"

## Manual Testing Checklist

- [ ] Map loads correctly
- [ ] All districts are visible
- [ ] District borders render with correct styling
- [ ] State border renders with dark gray color
- [ ] Districts are clickable
- [ ] Tooltip appears on hover
- [ ] Tooltip shows correct district name
- [ ] Tooltip follows mouse cursor
- [ ] Pastel colors display correctly
- [ ] Layout is responsive
