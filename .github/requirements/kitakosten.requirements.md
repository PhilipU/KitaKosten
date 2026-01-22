# Requirements for KitaKosten Website

KitaKosten is a website which shows the different costs of daycare in each district (city or landkreis) in the federal state Baden-Württemberg in Germany.

## Layout

- The layout of the website is simple
- The page shows a map of Baden-Württemberg with the borders of the districts
- No road or other map content is shown - just the borders of the districts
- The user can click on each district
- Clicking or hovering over a district will open a tooltip
- On the right side of the map a table with all district daycare costs are shown
- There is a page title "Kita Preise im Raum Stuttgart"
- No Footer

## Map

- The map of Baden-Württemberg is shown with its border
- The contour of the state is shown as a dark gray line
- The contour of each district is shown as a light gray line
- The contours are accurate polygon shapes

## Table

- Right side of the map a table is shown
- The table has a column for district name
- The table has a column for daycare costs
- The table has a column for the daycare costs date
- The table is sortable
- Per default the most expensive district is on top
- The table should have no borders and appears seamlessly integrated
- The font of the table text should be thin
- By hovering over an table entry the district on the map should be highlighted as well

## Districts

- District can be a Landkreis, Stadtkreis or city, towns. Depending how granular the daycare costs are handled int the region
- If no daycare costs are available for the district (data source contains costs = 0) the district is shown as light-gray
- If costs are available the district is shown in a pastel color showing how expensive compared to other districts the costs are
- From green = cheap to red = expensive

## Tooltip

- The tooltip by clicking on a district will show the Name of the District
- The current daycare costs in EUR (€) are shown
- The last update date when the costs are fetched are shown
- When the costs from the data source is 0 ther should be an information "Keine Preise verfügbar"
- The source of the costs data should be shown also in the tooltip (URL)
- When the user clicks on a district they should be asked if they want to open the URL of the source
- The question text should be: "Die Kosten der Kita Preise für %DISTRICT% wurden aus folgender Quelle ermittelt:\n%SOURCE-URL%\nMöchten sie diese Seite aufrufen?"
- If answered with "Seite Öffnen" the source URL should be opened in a new browser TAB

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
- For each district a JSON file exists in the folder `/data/districts/`
- The name of the JSON file is the name of the district in lower case with ASCII characters only (e.g. ö -> oe)
- The JSON file of each district contains additional information for this district
- Part of the additional information are the costs of child daycare
- The costs are stored as an array due to historical data
- When creating the file for each district the following template should be used. The variables must be replaced by real data

    ```json
    {
        "name": "%DISTRICT-NAME%",
        "daycare-costs": [
            {
                "costs": 0,
                "date": "%TODAY%",
                "source": "",
            }
        ]
    }
    ```

## Real Data Acquisition

- Each data fetcher is written in `python`
- For each district a fetcher script is written in `/tools/fetcher/` e.g. `/tools/fetcher/stuttgart.json`
- The name of the fetcher script equals the name of the corresponding data JSON in `/data/districts/`
- For each district the source of the daycare costs must be researched (e.g. district web page)
- The fetcher then implements a automatic way to read the district daycare costs and adds the costs to the data JSON of that district
- The data JSON of the district only contains one data set per day (to limit the history length)
- If there are already data for the same day the old data for this day is overwritten

## Testing

- For testing, a local webserver must be run
- Playwright UI tests must be implemented

## UI Testing

- Check if each district can be clicked
