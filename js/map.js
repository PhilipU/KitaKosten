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

// Load district cost data
async function loadDistrictCosts(districtName) {
    try {
        const filename = toAsciiFilename(districtName);
        const response = await fetch(`../data/districts/${filename}.json?v=${Date.now()}`);
        if (!response.ok) {
            console.warn(`Could not load cost data for ${districtName}`);
            return null;
        }
        return await response.json();
    } catch (error) {
        console.warn(`Error loading cost data for ${districtName}:`, error);
        return null;
    }
}

// Get the latest cost entry from the costs array
function getLatestCost(costData) {
    if (!costData || !costData['daycare-costs'] || costData['daycare-costs'].length === 0) {
        return { costs: 0, date: null };
    }
    // Return the last entry (most recent)
    return costData['daycare-costs'][costData['daycare-costs'].length - 1];
}

// Get color based on cost (green = cheap, red = expensive)
function getCostColor(cost, minCost, maxCost) {
    if (cost === 0) {
        return '#d3d3d3'; // Light gray for no data
    }
    
    // Normalize cost to 0-1 range
    const normalized = (cost - minCost) / (maxCost - minCost);
    
    // Interpolate between green (#90ee90) and red (#ffb3b3)
    const r = Math.round(144 + normalized * (255 - 144));
    const g = Math.round(238 - normalized * (238 - 179));
    const b = Math.round(144 - normalized * (144 - 179));
    
    return `rgb(${r}, ${g}, ${b})`;
}

// Load district data and render the map
async function initMap() {
    const width = 900;
    const height = 900;
    
    // Set up SVG
    const svg = d3.select('#map')
        .attr('viewBox', `0 0 ${width} ${height}`)
        .attr('preserveAspectRatio', 'xMidYMid meet');

    const tooltip = d3.select('#tooltip');

    try {
        // Load district geometry data
        const data = await d3.json(`../data/districts.json?v=${Date.now()}`);
        
        // Load cost data for all districts
        const costDataPromises = data.features.map(f => 
            loadDistrictCosts(f.properties.name)
        );
        const costDataArray = await Promise.all(costDataPromises);
        
        // Merge cost data with geometry data
        data.features.forEach((feature, i) => {
            feature.properties.costData = costDataArray[i];
            const latestCost = getLatestCost(costDataArray[i]);
            feature.properties.costs = latestCost.costs;
            feature.properties.date = latestCost.date;
        });
        
        // Calculate min and max costs (excluding 0)
        const costsWithData = data.features
            .map(f => f.properties.costs)
            .filter(c => c > 0);
        
        const minCost = costsWithData.length > 0 ? Math.min(...costsWithData) : 0;
        const maxCost = costsWithData.length > 0 ? Math.max(...costsWithData) : 0;
        
        // Create projection using geoIdentity with fitSize for proper scaling
        const projection = d3.geoIdentity()
            .reflectY(true)  // Flip Y-axis since SVG Y increases downward
            .fitSize([width, height], data);  // Automatically scale to fit viewBox
        
        const pathGenerator = d3.geoPath()
            .projection(projection);

        // Create a group for districts
        const districtsGroup = svg.append('g')
            .attr('class', 'districts');

        // Draw districts
        const districts = districtsGroup.selectAll('.district')
            .data(data.features)
            .enter()
            .append('path')
            .attr('class', 'district')
            .attr('d', pathGenerator)
            .attr('fill', d => getCostColor(d.properties.costs, minCost, maxCost))
            .on('click', function(event, d) {
                showTooltip(event, d);
            })
            .on('mouseenter', function(event, d) {
                d3.select(this).style('opacity', '0.7');
                showTooltip(event, d);
            })
            .on('mousemove', function(event, d) {
                updateTooltipPosition(event);
            })
            .on('mouseleave', function(event, d) {
                d3.select(this).style('opacity', '');
                hideTooltip();
            });

        // Draw state border (simple approach: draw border around all districts group)
        // No separate state border path needed since district borders define the state

    } catch (error) {
        console.error('Error loading district data:', error);
    }
}

// Tooltip functions
function showTooltip(event, districtData) {
    const tooltip = d3.select('#tooltip');
    const name = districtData.properties.name;
    const costs = districtData.properties.costs;
    const date = districtData.properties.date;
    
    let content = `<strong>${name}</strong><br>`;
    
    if (costs === 0 || !date) {
        content += 'Keine Preise verfügbar';
    } else {
        content += `Kosten: ${costs.toFixed(2)} €<br>`;
        content += `Stand: ${date}`;
    }
    
    tooltip.html(content)
        .classed('visible', true);
    updateTooltipPosition(event);
}

function updateTooltipPosition(event) {
    const tooltip = d3.select('#tooltip');
    tooltip.style('left', (event.pageX + 10) + 'px')
        .style('top', (event.pageY - 10) + 'px');
}

function hideTooltip() {
    const tooltip = d3.select('#tooltip');
    tooltip.classed('visible', false);
}

// Initialize map when page loads
document.addEventListener('DOMContentLoaded', initMap);
