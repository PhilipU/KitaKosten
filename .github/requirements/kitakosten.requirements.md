# Requirements for KitaKosten Website

KitaKosten is a website which shows the different costs of childcare in each district in the federal state Baden-Württemberg in Germany.

## Layout

- The layout of the website is simple
- The page shows a map of Baden-Württemberg with the borders of the districts
- No road or other map content is shown - just the borders of the districts
- The user can click on each district
- Clicking on a district will open a tooltip with the name of the district
- There is a page title "Kita Preise in Baden-Württemberg"
- No Footer

## Map

- The map of Baden-Württemberg is shown with its border
- The contour of the state is shown as a dark gray line
- The contour of each district is shown as a light gray line
- The contours are accurate polygon shapes

## Style

- Pastel colors are used
- The website is very bright and friendly
- Minimalist design, thin lines, small font
- The background behind the map is completely white on the whole page
- The page title is just a large text in a slim font without special background

## Distribution

- The website is delivered as is - no compilation, no packaging

## Dynamic content

- JavaScript can be used for dynamic content presentation

## Data Source

- Data source is used to store the polygon coordinates for each district

## Testing

- For testing, a local webserver must be run
- Playwright UI tests must be implemented

## UI Testing

- Check if each district can be clicked
