// Rename district files to use hyphens instead of underscores
const fs = require('fs');
const path = require('path');

const districtsDir = path.join('data', 'districts');
const files = fs.readdirSync(districtsDir);

files.forEach(file => {
    if (!file.endsWith('.json')) return;
    
    const oldPath = path.join(districtsDir, file);
    const newFile = file.replace(/_/g, '-');
    const newPath = path.join(districtsDir, newFile);
    
    if (oldPath !== newPath) {
        fs.renameSync(oldPath, newPath);
        console.log(`Renamed: ${file} -> ${newFile}`);
    }
});

console.log('\nAll files renamed successfully!');
