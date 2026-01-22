// Create individual JSON files for each district with daycare cost data
const fs = require('fs');
const path = require('path');

// Function to convert district name to ASCII filename
function toAsciiFilename(name) {
    return name
        .toLowerCase()
        .replace(/ä/g, 'ae')
        .replace(/ö/g, 'oe')
        .replace(/ü/g, 'ue')
        .replace(/ß/g, 'ss')
        .replace(/\s+/g, '-')
        .replace(/[()]/g, '');
}

// Load districts.json
const districtsData = JSON.parse(fs.readFileSync('data/districts.json', 'utf8'));

// Create districts folder if it doesn't exist
const districtsDir = path.join('data', 'districts');
if (!fs.existsSync(districtsDir)) {
    fs.mkdirSync(districtsDir, { recursive: true });
}

// Get today's date in ISO format
const today = new Date().toISOString().split('T')[0];

// Create a JSON file for each district
districtsData.features.forEach(feature => {
    const districtName = feature.properties.name;
    const filename = toAsciiFilename(districtName) + '.json';
    const filepath = path.join(districtsDir, filename);
    
    const districtData = {
        "name": districtName,
        "daycare-costs": [
            {
                "costs": 0,
                "date": today
            }
        ]
    };
    
    fs.writeFileSync(filepath, JSON.stringify(districtData, null, 4));
    console.log(`Created: ${filename}`);
});

console.log('\nAll district files created successfully!');
