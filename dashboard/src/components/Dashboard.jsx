import { useState, useMemo } from 'react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  AreaChart, Area, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar
} from 'recharts';
import { processData } from '../utils/dataParser';
import './Dashboard.css';

const Dashboard = ({ data, fileInfo, onReset }) => {
  const [activeTab, setActiveTab] = useState('overview');
  
  const parsedMetrics = useMemo(() => processData(data), [data]);

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="custom-tooltip">
          <p className="label">{`${label}`}</p>
          {payload.map((entry, index) => (
            <p key={index} style={{ color: entry.color }}>
              {`${entry.name}: ${entry.value}`}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="dashboard-container">
      <div className="dashboard-header glass-panel">
        <div className="file-info">
          <h2>Dashboard Overview</h2>
          <p>Dataset: <strong>{fileInfo.name}</strong> ({parsedMetrics.totalRecords} records)</p>
        </div>
        <button className="btn-secondary" onClick={onReset}>
          Upload New File
        </button>
      </div>

      <div className="stats-row">
        {parsedMetrics.corrData.map((corr, idx) => (
          <div key={idx} className="stat-card glass-panel">
            <h3>{corr.name} Corr</h3>
            <p className="stat-val">{corr.value.toFixed(2)}</p>
            <div className={`trend-bar ${corr.value > 0.7 ? 'high' : 'med'}`}></div>
          </div>
        ))}
        <div className="stat-card glass-panel">
          <h3>Total Records</h3>
          <p className="stat-val">{parsedMetrics.totalRecords}</p>
          <div className="trend-bar neutral"></div>
        </div>
      </div>

      <div className="charts-grid border-glow">
        {/* Gender Chart */}
        <div className="chart-card glass-panel">
          <h3>Scores by Gender</h3>
          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={parsedMetrics.genderData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" vertical={false} />
                <XAxis dataKey="name" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" domain={[0, 100]} />
                <Tooltip content={<CustomTooltip />} />
                <Legend iconType="circle" />
                <Bar dataKey="Math" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Reading" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Writing" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Race Chart */}
        <div className="chart-card glass-panel">
          <h3>Scores by Race/Ethnicity</h3>
          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={parsedMetrics.raceData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" vertical={false} />
                <XAxis dataKey="name" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" domain={[0, 100]} />
                <Tooltip content={<CustomTooltip />} />
                <Legend iconType="circle" />
                <Bar dataKey="Math" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Reading" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Writing" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Distribution Chart */}
        <div className="chart-card glass-panel span-full">
          <h3>Math Score Distribution</h3>
          <div className="chart-wrapper distribution-chart">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={parsedMetrics.distributionData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <XAxis dataKey="range" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <Tooltip content={<CustomTooltip />} />
                <Area type="monotone" dataKey="count" stroke="#3b82f6" fillOpacity={1} fill="url(#colorCount)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="section-title">
        <h2>Analytical Insights & Observations</h2>
      </div>

      <div className="info-grid">
        <div className="info-card glass-panel">
          <h3>Data Preparation & Grading</h3>
          <p>For a particular course, the total marks is 100 with a passmark set at 35.</p>
          <ul>
            <li>&gt;= 95: Outstanding (O)</li>
            <li>&gt;= 81: Very Good (A)</li>
            <li>&gt;= 71: Good (B)</li>
            <li>&gt;= 61: Average (C)</li>
            <li>&gt;= 51: Sufficient (D)</li>
            <li>&gt;= 41: Passable (E)</li>
            <li>&lt; 41: Fail (F)</li>
          </ul>
        </div>

        <div className="info-card glass-panel">
          <h3>Gender Performance</h3>
          <p>Out of the total number of students, 51.89% are females while 48.20% are males.</p>
          <ul>
            <li>The majority of students who earned an O grade were female.</li>
            <li>More female students received A and B Grade relative to male students.</li>
            <li>Overall, female students outperformed male counterparts.</li>
          </ul>
        </div>

        <div className="info-card glass-panel">
          <h3>Nutritional Impact</h3>
          <p>Students who had the standard lunch performed very well, while those with free/reduced lunch generally scored lower.</p>
          <p>It is very evident that food and nutrition play a vital role in physically and academically healthy development.</p>
        </div>

        <div className="info-card glass-panel">
          <h3>Parental Education</h3>
          <p>Students whose parents hold a master's degree have a higher overall percentage. Conversely, those whose parental education level is 'high school' or 'some high school' have a correspondingly lower success rate.</p>
        </div>

        <div className="info-card glass-panel">
          <h3>Test Preparation</h3>
          <p>Students who have completed their test preparations have definitively scored better, compared to ones who did not complete their preparation courses.</p>
        </div>

        <div className="info-card glass-panel">
          <h3>Race/Ethnicity Group</h3>
          <p>Performance of Group E is the best among all. Group D and C have nearly similar performance levels. The average score of Group E is the highest, while the average of Group A is the lowest.</p>
        </div>

        <div className="info-card glass-panel">
          <h3>Graph-Based Clustering (Sosyal Ağ Analizi)</h3>
          <p>Bu bölümde öğrenciler arasındaki benzerlikleri incelemek için grafik tabanlı bir yöntem kullanılmıştır. Her öğrenci bir düğüm (node) olarak temsil edilmiştir.</p>
          <ul>
            <li>Benzer özelliklere sahip öğrenciler arasında bağlantılar (edge) kurulmuştur.</li>
            <li><strong>Sonuç:</strong> Grafik incelendiğinde benzer puanlara sahip öğrencilerin birbirine bağlandığı görülmektedir. Bu da veri içinde doğal grupların oluştuğunu göstermektedir.</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
