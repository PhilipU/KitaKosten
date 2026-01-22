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
        // Load district data
        const data = await d3.json('../data/districts.json');
        
        // Create projection for Baden-Württemberg
        // Center approximately at the center of Baden-Württemberg
        const projection = d3.geoMercator()
            .center([9.0, 48.5])
            .scale(10000)
            .translate([width / 2, height / 2]);

        const pathGenerator = d3.geoPath().projection(projection);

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
            .on('click', function(event, d) {
                showTooltip(event, d.properties.name);
            })
            .on('mouseenter', function(event, d) {
                d3.select(this).style('fill', '#b8d8e4');
                showTooltip(event, d.properties.name);
            })
            .on('mousemove', function(event, d) {
                updateTooltipPosition(event);
            })
            .on('mouseleave', function(event, d) {
                d3.select(this).style('fill', '');
                hideTooltip();
            });

        // Draw state border (outline of all districts combined)
        const stateBorder = svg.append('path')
            .datum(data)
            .attr('class', 'state-border')
            .attr('d', pathGenerator);

    } catch (error) {
        console.error('Error loading district data:', error);
    }
}

// Tooltip functions
function showTooltip(event, text) {
    const tooltip = d3.select('#tooltip');
    tooltip.text(text)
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
