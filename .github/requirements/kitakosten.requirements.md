# Requirements for KitaKosten Website

Kita Kosten is a website which shows the different costs of children care in each district in the federal state Baden-Württemberg in Germany.

## File Structure

- HTML files go to `/html/`
- Javascript goes to `/js`
- Data sources go to `/data`
- Test related files go to `/tests`
- Scripts and Tools not needed for the website itself (e.g. python scripts to fetch some data) go to `/tools`

## Layout

- The layout of the website is simple
- The page shows a map of Baden-Württemberg with the borders of the districts
- No road or other map content is shown - just the borders of the districts
- The user can click on each district
- On click of a district will open a tooltip with the name of the district
- No Header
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

## Distribution

- The website is delivered as is - no compilation, no packaging

## Dynamic content

- Javascript can be used for dynamic content presentation

## Data Source

- Data source is used to store the polygon coordinates for each district

## Testing

- For testing a local webserver must be run
- Playwright ui tests must be implemented

## UI Testing

- Check if each district can be clicked
