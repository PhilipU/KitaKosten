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
        const data = await d3.json(`../data/districts.json?v=${Date.now()}`);
        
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

        // Draw state border (simple approach: draw border around all districts group)
        // No separate state border path needed since district borders define the state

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
