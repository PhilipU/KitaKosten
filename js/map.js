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
        return { costs: 0, date: null, source: null };
    }
    // Return the last entry (most recent)
    const latestEntry = costData['daycare-costs'][costData['daycare-costs'].length - 1];
    return {
        costs: latestEntry.costs || 0,
        date: latestEntry.date || null,
        source: latestEntry.source || null
    };
}

// Get color based on cost (green = cheap, yellow = median, orange/red = expensive)
function getCostColor(cost, minCost, maxCost) {
    if (cost === 0) {
        return '#d3d3d3'; // Light gray for no data
    }
    
    // Normalize cost to 0-1 range
    const normalized = (cost - minCost) / (maxCost - minCost);
    
    // Color stops: green -> yellow -> orange -> red
    // Use piecewise interpolation for better color spread
    let r, g, b;
    
    if (normalized < 0.33) {
        // Green to Yellow (0-0.33)
        const t = normalized / 0.33;
        r = Math.round(144 + t * (255 - 144));  // 144 -> 255
        g = Math.round(238 - t * (238 - 255));  // 238 -> 255
        b = Math.round(144 - t * (144 - 150));  // 144 -> 150
    } else if (normalized < 0.67) {
        // Yellow to Orange (0.33-0.67)
        const t = (normalized - 0.33) / 0.34;
        r = 255;                                 // 255 -> 255
        g = Math.round(255 - t * (255 - 200));  // 255 -> 200
        b = Math.round(150 - t * (150 - 150));  // 150 -> 150
    } else {
        // Orange to Red (0.67-1.0)
        const t = (normalized - 0.67) / 0.33;
        r = 255;                                 // 255 -> 255
        g = Math.round(200 - t * (200 - 179));  // 200 -> 179
        b = Math.round(150 - t * (150 - 179));  // 150 -> 179
    }
    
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
            feature.properties.source = latestCost.source;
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
            .attr('data-district-name', d => d.properties.name)
            .attr('d', pathGenerator)
            .attr('fill', d => getCostColor(d.properties.costs, minCost, maxCost))
            .on('click', function(event, d) {
                event.stopPropagation();
                const source = d.properties.source;
                if (source) {
                    showSourceModal(d.properties.name, source);
                } else {
                    showTooltip(event, d);
                }
            })
            .on('mouseenter', function(event, d) {
                d3.select(this).classed('highlighted', true);
                showTooltip(event, d);
            })
            .on('mousemove', function(event, d) {
                updateTooltipPosition(event);
            })
            .on('mouseleave', function(event, d) {
                d3.select(this).classed('highlighted', false);
                hideTooltip();
            });

        // Draw state border (simple approach: draw border around all districts group)
        // No separate state border path needed since district borders define the state

        // Populate table with district data
        populateTable(data.features);

    } catch (error) {
        console.error('Error loading district data:', error);
    }
}

// Table functionality
let currentSort = { column: 'costs', order: 'desc' };

function populateTable(features) {
    // Sort data by costs descending (default)
    const sortedData = [...features].sort((a, b) => {
        return sortData(a, b, 'costs', 'desc');
    });
    
    renderTable(sortedData);
    setupSortHandlers(features);
}

function sortData(a, b, column, order) {
    let aVal, bVal;
    
    switch(column) {
        case 'name':
            aVal = a.properties.name;
            bVal = b.properties.name;
            break;
        case 'costs':
            aVal = a.properties.costs;
            bVal = b.properties.costs;
            break;
        case 'date':
            aVal = a.properties.date || '';
            bVal = b.properties.date || '';
            break;
    }
    
    if (order === 'asc') {
        return aVal > bVal ? 1 : aVal < bVal ? -1 : 0;
    } else {
        return aVal < bVal ? 1 : aVal > bVal ? -1 : 0;
    }
}

function renderTable(data) {
    const tbody = document.getElementById('table-body');
    tbody.innerHTML = '';
    
    data.forEach(feature => {
        const row = document.createElement('tr');
        const name = feature.properties.name;
        const costs = feature.properties.costs;
        const date = feature.properties.date;
        
        let costsText = costs > 0 ? `${costs.toFixed(2)} €` : '-';
        let dateText = date || '-';
        
        row.setAttribute('data-district-name', name);
        row.innerHTML = `
            <td>${name}</td>
            <td class="cost-cell">${costsText}</td>
            <td class="date-cell">${dateText}</td>
        `;
        
        // Add hover event listeners to highlight district on map
        row.addEventListener('mouseenter', () => {
            const district = document.querySelector(`.district[data-district-name="${name}"]`);
            if (district) {
                district.classList.add('highlighted');
            }
        });
        
        row.addEventListener('mouseleave', () => {
            const district = document.querySelector(`.district[data-district-name="${name}"]`);
            if (district) {
                district.classList.remove('highlighted');
            }
        });
        
        tbody.appendChild(row);
    });
}

function setupSortHandlers(features) {
    const headers = document.querySelectorAll('th.sortable');
    
    // Set initial sort indicator
    updateSortIndicators();
    
    headers.forEach(header => {
        header.addEventListener('click', () => {
            const column = header.dataset.column;
            
            // Toggle order if same column, otherwise default to desc for costs, asc for others
            if (currentSort.column === column) {
                currentSort.order = currentSort.order === 'asc' ? 'desc' : 'asc';
            } else {
                currentSort.column = column;
                currentSort.order = column === 'costs' ? 'desc' : 'asc';
            }
            
            // Sort and render
            const sortedData = [...features].sort((a, b) => {
                return sortData(a, b, currentSort.column, currentSort.order);
            });
            
            renderTable(sortedData);
            updateSortIndicators();
        });
    });
}

function updateSortIndicators() {
    const headers = document.querySelectorAll('th.sortable');
    headers.forEach(header => {
        header.classList.remove('sort-asc', 'sort-desc');
        if (header.dataset.column === currentSort.column) {
            header.classList.add(currentSort.order === 'asc' ? 'sort-asc' : 'sort-desc');
        }
    });
}

// Tooltip functions
function showTooltip(event, districtData) {
    const tooltip = d3.select('#tooltip');
    const name = districtData.properties.name;
    const costs = districtData.properties.costs;
    const date = districtData.properties.date;
    const source = districtData.properties.source;
    
    let content = `<strong>${name}</strong><br>`;
    
    if (costs === 0 || !date) {
        content += 'Keine Preise verfügbar';
    } else {
        content += `Kosten: ${costs.toFixed(2)} €<br>`;
        content += `Stand: ${date}`;
        if (source) {
            content += `<br><a href="${source}" target="_blank" style="color: #0066cc; font-size: 11px; text-decoration: none;">${source}</a> <span style="color: #888; font-size: 10px;">(zum öffnen klicken)</span>`;
        }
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

// Make table container draggable
function makeDraggable() {
    const tableContainer = document.getElementById('table-container');
    const tableHeader = document.getElementById('table-header');
    
    let isDragging = false;
    let currentX;
    let currentY;
    let initialX;
    let initialY;
    let xOffset = 0;
    let yOffset = 0;

    // Drag functionality
    tableHeader.addEventListener('mousedown', dragStart);
    document.addEventListener('mousemove', drag);
    document.addEventListener('mouseup', dragEnd);

    function dragStart(e) {
        initialX = e.clientX - xOffset;
        initialY = e.clientY - yOffset;

        if (e.target === tableHeader || e.target.parentElement === tableHeader) {
            isDragging = true;
        }
    }

    function drag(e) {
        if (isDragging) {
            e.preventDefault();
            
            currentX = e.clientX - initialX;
            currentY = e.clientY - initialY;

            xOffset = currentX;
            yOffset = currentY;

            setTranslate(currentX, currentY, tableContainer);
        }
    }

    function dragEnd(e) {
        initialX = currentX;
        initialY = currentY;
        isDragging = false;
    }

    function setTranslate(xPos, yPos, el) {
        el.style.transform = `translate3d(${xPos}px, ${yPos}px, 0)`;
    }
}

// Initialize map when page loads
document.addEventListener('DOMContentLoaded', () => {
    initMap();
    makeDraggable();
    setupModal();
});

// Modal dialog functions
function setupModal() {
    const modal = document.getElementById('source-modal');
    const openBtn = document.getElementById('modal-open');
    const cancelBtn = document.getElementById('modal-cancel');
    
    // Close modal on cancel
    cancelBtn.addEventListener('click', () => {
        modal.classList.remove('visible');
    });
    
    // Close modal when clicking outside
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('visible');
        }
    });
    
    // Close modal on Escape key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && modal.classList.contains('visible')) {
            modal.classList.remove('visible');
        }
    });
}

function showSourceModal(districtName, sourceUrl) {
    const modal = document.getElementById('source-modal');
    const message = document.getElementById('modal-message');
    const openBtn = document.getElementById('modal-open');
    
    // Set message with line breaks using innerHTML for proper formatting
    message.innerHTML = `Die Kosten der Kita Preise für ${districtName} wurden aus folgender Quelle ermittelt:<br><br><strong>${sourceUrl}</strong><br><br>Möchten sie diese Seite aufrufen?`;
    
    // Remove old click handler and add new one
    const newOpenBtn = openBtn.cloneNode(true);
    openBtn.parentNode.replaceChild(newOpenBtn, openBtn);
    
    newOpenBtn.addEventListener('click', () => {
        window.open(sourceUrl, '_blank');
        modal.classList.remove('visible');
    });
    
    modal.classList.add('visible');
}
