const express = require('express');
const fs = require('fs');
const path = require('path');
const app = express();

const PORT = 3002;
const DATA_FILE = '/home/gas/ProyekSensorGas/subscriber/data_gas.json';

app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

// Fungsi baca data JSON
function readData() {
    try {
        if (fs.existsSync(DATA_FILE)) {
            const data = fs.readFileSync(DATA_FILE, 'utf8');
            return JSON.parse(data);
        }
    } catch (err) {
        console.error('Gagal baca file JSON:', err.message);
    }
    return [];
}

// Route utama
app.get('/', (req, res) => {
    const data = readData();
    const latest = data.length > 0 ? data[data.length - 1] : {};
    
    let avgPPM = 0, maxPPM = 0, minPPM = 0;
    let totalDanger = 0, totalWarning = 0, totalSafe = 0;
    
    if (data.length > 0) {
        const ppmArr = data.map(d => d.ppm);
        avgPPM = (ppmArr.reduce((a, b) => a + b, 0) / ppmArr.length).toFixed(1);
        maxPPM = Math.max(...ppmArr);
        minPPM = Math.min(...ppmArr);
        
        data.forEach(d => {
            if (d.status === 'danger') totalDanger++;
            else if (d.status === 'warning') totalWarning++;
            else totalSafe++;
        });
    }
    
    res.render('dashboard', {
        data: data.slice(-30).reverse(),
        latest: latest,
        avgPPM: avgPPM,
        maxPPM: maxPPM,
        minPPM: minPPM,
        totalDanger: totalDanger,
        totalWarning: totalWarning,
        totalSafe: totalSafe,
        total: data.length
    });
});

app.listen(PORT, '0.0.0.0', () => {
    console.log(`✅ Dashboard berjalan di:`);
    console.log(`   - http://localhost:${PORT}`);
    console.log(`   - http://192.168.1.225:${PORT}`);
});