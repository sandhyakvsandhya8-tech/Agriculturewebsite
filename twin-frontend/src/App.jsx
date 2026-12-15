import { useState, useEffect } from 'react'

function App() {
  const [page, setPage] = useState('upload')
  const [image, setImage] = useState(null)
  const [preview, setPreview] = useState(null)
  const [result, setResult] = useState('')
  const [loading, setLoading] = useState(false)
  const [twinData, setTwinData] = useState({ temp: 28, humidity: 72, soil: 45, health: 92 })
  const [lastDisease, setLastDisease] = useState('')
  const [lastConfidence, setLastConfidence] = useState(0)

  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const res = await fetch("http://localhost:5000/api/twin-status");
        const data = await res.json();
        if (data.temp) { setTwinData(data); }
      } catch (err) {}
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleImage = (e) => {
    const file = e.target.files[0]
    setImage(file)
    setPreview(URL.createObjectURL(file))
    setResult('')
  }

  const handleAnalyze = async () => {
    if (!image) { alert('Please select an image first!'); return }
    setLoading(true)
    const formData = new FormData()
    formData.append('file', image)
    try {
      const res = await fetch('http://localhost:5000/api/predict', { method: 'POST', body: formData })
      const data = await res.json()
      const cleanDisease = data.disease.replaceAll('__', ' ').replaceAll('_', ' ')
      const conf = Math.round(data.confidence)
      setResult(cleanDisease + ' - ' + conf + '% sure')
      setLastDisease(cleanDisease)
      setLastConfidence(conf)
      if (cleanDisease.toLowerCase().includes('healthy')) {
        setTwinData(prev => ({ ...prev, health: 95 }))
      } else {
        setTwinData(prev => ({ ...prev, health: 65 }))
      }
    } catch (err) { setResult('Backend not running! Start app.py first.') }
    setLoading(false)
  }

  const menuStyle = (p) => ({ background: page === p ? '#2e7d32' : 'white', color: page === p ? 'white' : '#2e7d32', padding: '10px 18px', border: '1px solid #2e7d32', borderRadius: '20px', cursor: 'pointer', fontWeight: 'bold' })

  const isHealthy = lastDisease.toLowerCase().includes('healthy')
  // Get plant name from disease - e.g. "Tomato Tomato mosaic virus" -> "Tomato", "Potato Early Blight" -> "Potato"
  const plantName = lastDisease ? lastDisease.split(' ')[0] : 'Plant'
  const displayDisease = lastDisease ? lastDisease : 'No Scan Yet - Upload a leaf first'

  return (
    <div style={{ fontFamily: 'Arial', backgroundColor: '#f0f8f0', minHeight: '100vh' }}>
      <div style={{ background: 'white', padding: '15px', textAlign: 'center', boxShadow: '0 2px 5px rgba(0,0,0,0.1)' }}>
        <h1 style={{ color: '#2e7d32', margin: '0 0 12px 0' }}>🌱 Plant Twin - Digital Twin</h1>
        <div style={{ display: 'flex', gap: '10px', justifyContent: 'center', flexWrap: 'wrap' }}>
          <button style={menuStyle('upload')} onClick={() => setPage('upload')}>📸 Upload</button>
          <button style={menuStyle('twin')} onClick={() => setPage('twin')}>🗺️ Twin Dashboard</button>
          <button style={menuStyle('timeline')} onClick={() => setPage('timeline')}>📈 Timeline</button>
          <button style={menuStyle('alerts')} onClick={() => setPage('alerts')}>⚠️ Alerts</button>
          <button style={menuStyle('login')} onClick={() => setPage('login')}>👤 Login</button>
        </div>
      </div>

      <div style={{ maxWidth: '800px', margin: '20px auto', padding: '0 15px' }}>
        {page === 'upload' && (
          <div style={{ background: 'white', padding: '30px', borderRadius: '15px', textAlign: 'center' }}>
            <h2>Upload Leaf Photo</h2>
            <p>Upload a leaf photo to check disease</p>
            <input type="file" accept="image/*" onChange={handleImage} />
            <br /><br />
            {preview && <img src={preview} alt="preview" style={{ width: '100%', maxHeight: '300px', objectFit: 'cover', borderRadius: '10px' }} />}
            <br /><br />
            <button onClick={handleAnalyze} style={{ background: '#2e7d32', color: 'white', padding: '12px 30px', border: 'none', borderRadius: '8px', fontSize: '18px', cursor: 'pointer' }}>
              {loading ? 'Analyzing...' : 'Analyze 🔍'}
            </button>
            {result && <div style={{ marginTop: '20px', padding: '15px', background: '#e8f5e9', borderRadius: '10px' }}><h2>Result:</h2><p style={{ fontSize: '20px', fontWeight: 'bold' }}>{result}</p></div>}
          </div>
        )}

        {page === 'twin' && (
          <div style={{ background: 'white', padding: '25px', borderRadius: '15px' }}>
            <h2>🗺️ Twin Dashboard - My Farm</h2>
            <p>Live copy of your farm - Health: {twinData.health}% (Updates every 5 sec)</p>
            <p style={{ fontWeight: 'bold' }}>Last Scan: {lastDisease ? lastDisease + ' - ' + lastConfidence + '% sure' : 'No scan yet'}</p>
            <div style={{ background: '#c8e6c9', height: '250px', borderRadius: '12px', position: 'relative', border: '2px solid #2e7d32' }}>
              <span style={{ position: 'absolute', top: '30px', left: '60px', fontSize: '35px' }}>🌿</span>
              <span style={{ position: 'absolute', top: '50px', left: '200px', fontSize: '35px' }}>🌿</span>
              <span style={{ position: 'absolute', top: '120px', left: '120px', fontSize: '35px' }}>🍂</span>
              <span style={{ position: 'absolute', top: '150px', left: '300px', fontSize: '35px' }}>🌿</span>
              <span style={{ position: 'absolute', top: '40px', left: '350px', fontSize: '35px' }}>🌿</span>
              <p style={{ position: 'absolute', bottom: '5px', left: '10px', fontSize: '13px' }}>Plot A - 120 Plants | 🟢 110 Healthy | 🟡 7 Warning | 🔴 3 Diseased</p>
            </div>
            <div style={{ display: 'flex', gap: '12px', marginTop: '15px', flexWrap: 'wrap' }}>
              <div style={{ flex: 1, background: '#e3f2fd', padding: '15px', borderRadius: '10px', textAlign: 'center' }}><h3>🌡️ Temp</h3><p style={{ fontSize: '24px', fontWeight: 'bold' }}>{twinData.temp}°C</p></div>
              <div style={{ flex: 1, background: '#e0f2f1', padding: '15px', borderRadius: '10px', textAlign: 'center' }}><h3>💧 Humidity</h3><p style={{ fontSize: '24px', fontWeight: 'bold' }}>{twinData.humidity}%</p></div>
              <div style={{ flex: 1, background: '#fff3e0', padding: '15px', borderRadius: '10px', textAlign: 'center' }}><h3>🌱 Soil</h3><p style={{ fontSize: '24px', fontWeight: 'bold' }}>{twinData.soil}%</p></div>
            </div>
            <p style={{ fontSize: '13px', color: 'green', marginTop: '10px' }}>● LIVE - Polling every 5 seconds</p>
          </div>
        )}

        {page === 'timeline' && (
          <div style={{ background: 'white', padding: '25px', borderRadius: '15px' }}>
            <h2>📈 Plant Timeline - Disease Over Time</h2>
            <p>Disease severity % over last 7 days</p>
            {[5, 8, 12, 18, 15, 25, 30].map((v, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '10px', margin: '8px 0' }}>
                <span style={{ width: '60px' }}>Day {i + 1}</span>
                <div style={{ background: '#e8f5e9', width: '100%', borderRadius: '10px' }}>
                  <div style={{ background: v > 20 ? '#e53935' : '#2e7d32', width: v * 3 + '%', padding: '8px', borderRadius: '10px', color: 'white', fontWeight: 'bold' }}>{v}%</div>
                </div>
              </div>
            ))}
            {lastDisease && <p style={{ fontWeight: 'bold' }}>Latest Scan: {lastDisease} - {lastConfidence}%</p>}
            <p style={{ color: '#e53935', fontWeight: 'bold' }}>⚠️ Disease is increasing! Check Alerts page.</p>
          </div>
        )}

        {/* 4. ALERTS - ALL 3 ALWAYS SHOW */}
        {page === 'alerts' && (
          <div>
            <h2 style={{ background: 'white', padding: '20px', borderRadius: '15px' }}>⚠️ Alerts & Recommendations</h2>

            {/* HIGH - ALWAYS SHOW */}
            <div style={{ background: '#ffebee', padding: '20px', borderRadius: '15px', marginBottom: '12px', borderLeft: '6px solid red' }}>
              <h3>🔴 HIGH - {displayDisease}</h3>
              <p><b>Confidence:</b> {lastConfidence}% | <b>Plants:</b> 3 in Plot A | <b>Health:</b> {twinData.health}%</p>
              <p><b>Treatment:</b> {isHealthy ? 'No treatment needed. Plant is healthy.' : 'Remove affected leaves. Spray recommended fungicide. Avoid watering leaves.'}</p>
            </div>

            {/* MEDIUM - ALWAYS SHOW */}
            <div style={{ background: '#fff8e1', padding: '20px', borderRadius: '15px', marginBottom: '12px', borderLeft: '6px solid orange' }}>
              <h3>🟡 MEDIUM - High Humidity for {plantName}</h3>
              <p><b>Humidity:</b> {twinData.humidity}% - Fungus can spread fast on {plantName} plants.</p>
              <p><b>Advice:</b> Improve air flow for {plantName}. Water in morning only.</p>
            </div>

            {/* LOW - ALWAYS SHOW */}
            <div style={{ background: '#e8f5e9', padding: '20px', borderRadius: '15px', borderLeft: '6px solid green' }}>
              <h3>🟢 LOW - {plantName} Plants {isHealthy ? 'Healthy' : 'Monitoring'}</h3>
              <p><b>Status:</b> {isHealthy ? lastDisease + ' - All healthy. Continue normal care.' : plantName + ' other plants are healthy. Only few plants affected. Continue normal care for healthy ones.'}</p>
              <p><b>Confidence:</b> {lastConfidence}%</p>
            </div>
          </div>
        )}

        {page === 'login' && (
          <div style={{ background: 'white', padding: '30px', borderRadius: '15px', maxWidth: '400px', margin: '0 auto', textAlign: 'center' }}>
            <h2>👤 Farmer Login</h2>
            <input type="email" placeholder="Email" style={{ width: '100%', padding: '12px', margin: '8px 0', borderRadius: '8px', border: '1px solid #ccc' }} />
            <input type="password" placeholder="Password" style={{ width: '100%', padding: '12px', margin: '8px 0', borderRadius: '8px', border: '1px solid #ccc' }} />
            <button onClick={() => alert('Login saved! (Demo - JWT will be added later)')} style={{ width: '100%', background: '#2e7d32', color: 'white', padding: '12px', border: 'none', borderRadius: '8px', fontSize: '16px', cursor: 'pointer' }}>Login</button>
            <p style={{ fontSize: '13px', color: '#666' }}>Demo Login - Real JWT Auth in Step 8</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default App