// Fill district JSON files with test daycare costs (400-600€)
const fs = require('fs');
const path = require('path');

const districtsDir = path.join('data', 'districts');
const files = fs.readdirSync(districtsDir);

// Get today's date in ISO format
const today = new Date().toISOString().split('T')[0];

files.forEach(file => {
    if (!file.endsWith('.json')) return;
    
    const filepath = path.join(districtsDir, file);
    const data = JSON.parse(fs.readFileSync(filepath, 'utf8'));
    
    // Generate random cost between 400 and 600
    const randomCost = Math.floor(Math.random() * (600 - 400 + 1)) + 400;
    
    // Overwrite daycare-costs with new test data
    data['daycare-costs'] = [
        {
            "costs": randomCost,
            "date": today
        }
    ];
    
    fs.writeFileSync(filepath, JSON.stringify(data, null, 4));
    console.log(`Updated ${file}: ${randomCost} €`);
});

console.log('\nAll district files updated with test costs!');
