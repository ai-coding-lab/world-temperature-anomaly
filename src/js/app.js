/**
 * World Temperature Anomaly Map
 * Visualizes global warming through animated country temperature anomalies
 */

class TemperatureMap {
    constructor() {
        this.mapCanvas = document.getElementById('mapCanvas');
        this.mapCtx = this.mapCanvas.getContext('2d');
        this.graphCanvas = document.getElementById('graphCanvas');
        this.graphCtx = this.graphCanvas.getContext('2d');

        this.geoData = null;
        this.countryData = null;
        this.globalData = null;

        this.currentYear = 1880;
        this.startYear = 1880;
        this.endYear = 2025;
        this.isPlaying = false;
        this.animationInterval = null;
        this.speed = 200;

        this.projection = {
            scale: 1,
            offsetX: 0,
            offsetY: 0
        };

        this.init();
    }

    async init() {
        try {
            await this.loadData();
            this.setupCanvas();
            this.setupControls();
            this.render();
            document.getElementById('loading').classList.add('hidden');
        } catch (error) {
            console.error('Initialization failed:', error);
        }
    }

    async loadData() {
        const [geoResponse, countryResponse, globalResponse] = await Promise.all([
            fetch('data/countries.geojson'),
            fetch('data/country_anomalies.json'),
            fetch('data/global_anomalies.json')
        ]);

        this.geoData = await geoResponse.json();
        this.countryData = await countryResponse.json();
        this.globalData = await globalResponse.json();

        // Find actual year range based on country data availability
        const globalYears = Object.keys(this.globalData).map(Number).sort((a, b) => a - b);

        // Find max year with country data
        let maxCountryYear = 1880;
        for (const countryData of Object.values(this.countryData)) {
            const countryYears = Object.keys(countryData).map(Number);
            const countryMax = Math.max(...countryYears);
            if (countryMax > maxCountryYear) {
                maxCountryYear = countryMax;
            }
        }

        this.startYear = Math.max(1880, globalYears[0]);
        this.endYear = Math.min(maxCountryYear, globalYears[globalYears.length - 1]);
        this.currentYear = this.startYear;

        console.log(`Data range: ${this.startYear} - ${this.endYear}`);

        // Update slider
        const slider = document.getElementById('yearSlider');
        slider.min = this.startYear;
        slider.max = this.endYear;
        slider.value = this.startYear;
    }

    setupCanvas() {
        const container = this.mapCanvas.parentElement;
        const width = Math.min(container.clientWidth - 20, 600);
        const height = width * 0.6; // Aspect ratio for world map

        this.mapCanvas.width = width * 2; // Retina
        this.mapCanvas.height = height * 2;
        this.mapCanvas.style.width = width + 'px';
        this.mapCanvas.style.height = height + 'px';
        this.mapCtx.scale(2, 2);

        // Graph canvas
        const graphWidth = width;
        const graphHeight = 100;
        this.graphCanvas.width = graphWidth * 2;
        this.graphCanvas.height = graphHeight * 2;
        this.graphCanvas.style.width = graphWidth + 'px';
        this.graphCanvas.style.height = graphHeight + 'px';
        this.graphCtx.scale(2, 2);

        // Calculate projection
        this.projection.scale = width / 400;
        this.projection.offsetX = width / 2;
        this.projection.offsetY = height / 2 + 20;
    }

    setupControls() {
        const playBtn = document.getElementById('playBtn');
        const resetBtn = document.getElementById('resetBtn');
        const yearSlider = document.getElementById('yearSlider');
        const speedSelect = document.getElementById('speedSelect');

        playBtn.addEventListener('click', () => this.togglePlay());
        resetBtn.addEventListener('click', () => this.reset());

        yearSlider.addEventListener('input', (e) => {
            this.currentYear = parseInt(e.target.value);
            this.render();
        });

        speedSelect.addEventListener('change', (e) => {
            this.speed = parseInt(e.target.value);
            if (this.isPlaying) {
                this.stopAnimation();
                this.startAnimation();
            }
        });

        window.addEventListener('resize', () => {
            this.setupCanvas();
            this.render();
        });
    }

    togglePlay() {
        if (this.isPlaying) {
            this.stopAnimation();
        } else {
            this.startAnimation();
        }
    }

    startAnimation() {
        this.isPlaying = true;
        document.getElementById('playBtn').textContent = '⏸ Pause';

        this.animationInterval = setInterval(() => {
            this.currentYear++;
            if (this.currentYear > this.endYear) {
                this.currentYear = this.startYear;
            }
            document.getElementById('yearSlider').value = this.currentYear;
            this.render();
        }, this.speed);
    }

    stopAnimation() {
        this.isPlaying = false;
        document.getElementById('playBtn').textContent = '▶ Play';
        clearInterval(this.animationInterval);
    }

    reset() {
        this.stopAnimation();
        this.currentYear = this.startYear;
        document.getElementById('yearSlider').value = this.currentYear;
        this.render();
    }

    // Convert longitude/latitude to canvas coordinates (Mercator-like projection)
    project(lon, lat) {
        const x = (lon + 180) * (this.projection.scale * 0.9);
        const latRad = lat * Math.PI / 180;
        const y = (1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) * 90 * this.projection.scale;
        return [x, y];
    }

    // Get color for temperature anomaly
    getAnomalyColor(anomaly) {
        if (anomaly === null || anomaly === undefined) {
            return 'rgba(50, 50, 60, 0.8)'; // No data
        }

        // Clamp anomaly to -2 to +2 range
        const clamped = Math.max(-2, Math.min(2, anomaly));
        const normalized = (clamped + 2) / 4; // 0 to 1

        // Color gradient: blue -> white -> red
        let r, g, b;

        if (normalized < 0.5) {
            // Blue to white
            const t = normalized * 2;
            r = Math.round(0 + t * 255);
            g = Math.round(102 + t * 153);
            b = Math.round(255);
        } else {
            // White to red
            const t = (normalized - 0.5) * 2;
            r = Math.round(255);
            g = Math.round(255 - t * 200);
            b = Math.round(255 - t * 255);
        }

        return `rgb(${r}, ${g}, ${b})`;
    }

    // Draw a country polygon
    drawCountry(feature, fillColor) {
        const ctx = this.mapCtx;
        const geometry = feature.geometry;

        ctx.fillStyle = fillColor;
        ctx.strokeStyle = 'rgba(30, 30, 50, 0.8)';
        ctx.lineWidth = 0.5;

        const drawPolygon = (coordinates) => {
            ctx.beginPath();
            coordinates.forEach((ring, ringIndex) => {
                ring.forEach((coord, i) => {
                    const [x, y] = this.project(coord[0], coord[1]);
                    if (i === 0) {
                        ctx.moveTo(x, y);
                    } else {
                        ctx.lineTo(x, y);
                    }
                });
            });
            ctx.closePath();
            ctx.fill();
            ctx.stroke();
        };

        if (geometry.type === 'Polygon') {
            drawPolygon(geometry.coordinates);
        } else if (geometry.type === 'MultiPolygon') {
            geometry.coordinates.forEach(polygon => drawPolygon(polygon));
        }
    }

    // Render the map
    renderMap() {
        const ctx = this.mapCtx;
        const width = this.mapCanvas.width / 2;
        const height = this.mapCanvas.height / 2;

        // Clear canvas
        ctx.fillStyle = '#0a0a1a';
        ctx.fillRect(0, 0, width, height);

        // Draw ocean background with gradient
        const gradient = ctx.createRadialGradient(width/2, height/2, 0, width/2, height/2, width/2);
        gradient.addColorStop(0, '#0d1a2d');
        gradient.addColorStop(1, '#050a15');
        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, width, height);

        // Draw each country
        this.geoData.features.forEach(feature => {
            const countryId = feature.id;
            let anomaly = null;

            if (this.countryData[countryId] && this.countryData[countryId][this.currentYear]) {
                anomaly = this.countryData[countryId][this.currentYear];
            }

            const color = this.getAnomalyColor(anomaly);
            this.drawCountry(feature, color);
        });

        // Add glow effect for high anomaly years
        const globalAnomaly = this.globalData[this.currentYear] || 0;
        if (globalAnomaly > 0.5) {
            ctx.fillStyle = `rgba(255, 100, 50, ${globalAnomaly * 0.05})`;
            ctx.fillRect(0, 0, width, height);
        }
    }

    // Render the graph
    renderGraph() {
        const ctx = this.graphCtx;
        const width = this.graphCanvas.width / 2;
        const height = this.graphCanvas.height / 2;
        const padding = { top: 15, right: 15, bottom: 20, left: 35 };
        const graphWidth = width - padding.left - padding.right;
        const graphHeight = height - padding.top - padding.bottom;

        // Clear canvas
        ctx.fillStyle = 'rgba(10, 10, 26, 0.9)';
        ctx.fillRect(0, 0, width, height);

        // Get data range
        const years = Object.keys(this.globalData).map(Number).filter(y => y >= this.startYear);
        const values = years.map(y => this.globalData[y]);
        const minVal = Math.min(...values, -0.5);
        const maxVal = Math.max(...values, 1.5);

        // Draw zero line
        const zeroY = padding.top + graphHeight * (maxVal / (maxVal - minVal));
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.2)';
        ctx.lineWidth = 1;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.moveTo(padding.left, zeroY);
        ctx.lineTo(width - padding.right, zeroY);
        ctx.stroke();
        ctx.setLineDash([]);

        // Draw temperature line
        ctx.strokeStyle = '#ff6b6b';
        ctx.lineWidth = 2;
        ctx.beginPath();

        let lastX, lastY;
        years.forEach((year, i) => {
            const x = padding.left + (year - this.startYear) / (this.endYear - this.startYear) * graphWidth;
            const y = padding.top + (maxVal - this.globalData[year]) / (maxVal - minVal) * graphHeight;

            if (i === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }

            if (year <= this.currentYear) {
                lastX = x;
                lastY = y;
            }
        });
        ctx.stroke();

        // Highlight current position
        if (lastX !== undefined) {
            // Draw filled area up to current year
            ctx.fillStyle = 'rgba(255, 107, 107, 0.2)';
            ctx.beginPath();
            ctx.moveTo(padding.left, zeroY);

            years.filter(y => y <= this.currentYear).forEach((year, i) => {
                const x = padding.left + (year - this.startYear) / (this.endYear - this.startYear) * graphWidth;
                const y = padding.top + (maxVal - this.globalData[year]) / (maxVal - minVal) * graphHeight;
                ctx.lineTo(x, y);
            });

            ctx.lineTo(lastX, zeroY);
            ctx.closePath();
            ctx.fill();

            // Draw current position marker
            ctx.fillStyle = '#fff';
            ctx.beginPath();
            ctx.arc(lastX, lastY, 5, 0, Math.PI * 2);
            ctx.fill();

            // Glow effect
            ctx.shadowColor = '#ff6b6b';
            ctx.shadowBlur = 10;
            ctx.beginPath();
            ctx.arc(lastX, lastY, 4, 0, Math.PI * 2);
            ctx.fill();
            ctx.shadowBlur = 0;
        }

        // Draw axis labels
        ctx.fillStyle = '#888';
        ctx.font = '10px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(this.startYear, padding.left, height - 5);
        ctx.textAlign = 'right';
        ctx.fillText(this.endYear, width - padding.right, height - 5);

        ctx.textAlign = 'right';
        ctx.fillText(`+${maxVal.toFixed(1)}°C`, padding.left - 3, padding.top + 10);
        ctx.fillText(`${minVal.toFixed(1)}°C`, padding.left - 3, height - padding.bottom);
    }

    // Update UI elements
    updateUI() {
        const yearValue = document.getElementById('yearValue');
        const anomalyValue = document.getElementById('anomalyValue');
        const sliderYear = document.getElementById('sliderYear');

        yearValue.textContent = this.currentYear;
        sliderYear.textContent = this.currentYear;

        const anomaly = this.globalData[this.currentYear];
        if (anomaly !== undefined) {
            const sign = anomaly >= 0 ? '+' : '';
            anomalyValue.textContent = `${sign}${anomaly.toFixed(2)}°C`;

            // Update map canvas glow class
            this.mapCanvas.classList.remove('hot', 'cold');

            // Color based on anomaly
            if (anomaly < 0) {
                anomalyValue.style.color = '#6bcbff';
                yearValue.style.textShadow = '0 0 40px rgba(107, 203, 255, 0.5)';
                this.mapCanvas.classList.add('cold');
            } else if (anomaly < 0.5) {
                anomalyValue.style.color = '#ffd93d';
                yearValue.style.textShadow = '0 0 40px rgba(255, 217, 61, 0.5)';
            } else {
                anomalyValue.style.color = '#ff6b6b';
                yearValue.style.textShadow = '0 0 40px rgba(255, 107, 107, 0.5)';
                this.mapCanvas.classList.add('hot');
            }
        }
    }

    // Main render function
    render() {
        this.renderMap();
        this.renderGraph();
        this.updateUI();
    }
}

// Create floating particles for background effect
function createParticles() {
    const container = document.getElementById('particles');
    if (!container) return;

    for (let i = 0; i < 20; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.left = Math.random() * 100 + '%';
        particle.style.animationDelay = Math.random() * 15 + 's';
        particle.style.animationDuration = (10 + Math.random() * 10) + 's';
        particle.style.opacity = 0.2 + Math.random() * 0.3;
        particle.style.width = (2 + Math.random() * 4) + 'px';
        particle.style.height = particle.style.width;
        container.appendChild(particle);
    }
}

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', () => {
    createParticles();
    new TemperatureMap();
});
