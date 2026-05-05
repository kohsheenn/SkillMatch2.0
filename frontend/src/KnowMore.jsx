import { useRef, useState, useEffect } from "react";
import "./KnowMore.css";

// ── reusable mini components ──────────────────────────────────────────────────

function ProgressBar({ label, value, pct, highlight }) {
  return (
    <div className="prog-row">
      <div className="prog-label">
        <span>{label}</span>
        <span className="prog-value">{value}</span>
      </div>
      <div className="prog-track">
        <div
          className="prog-fill"
          style={{
            width: `${pct}%`,
            background: highlight
              ? "linear-gradient(90deg,#f59e0b,#bc7d10)"
              : "linear-gradient(90deg,rgba(91, 240, 240, 0.78),rgba(62, 159, 180, 0.68))",
          }}
        />
      </div>
    </div>
  );
}

function StatBadge({ label, value, sub }) {
  return (
    <div className="stat-badge">
      <div className="stat-value">{value}</div>
      <div className="stat-label">{label}</div>
      {sub && <div className="stat-sub">{sub}</div>}
    </div>
  );
}

function Tag({ label, type }) {
  return <span className={`trend-tag tag-${type}`}>{label}</span>;
}

function DonutChart() {
  return (
    <div className="donut-container">
      
      <h3 className="donut-title">Market Share by Segment</h3>

      <div className="donut-wrapper">
        <svg viewBox="0 0 200 200" className="donut">
          
          {/* background */}
          <circle cx="100" cy="100" r="70" fill="none" stroke="#1e293b" strokeWidth="25"/>

          {/* segments */}
          <circle cx="100" cy="100" r="70"
            stroke="#1e3a5f" strokeWidth="25"
            strokeDasharray="136 440" strokeDashoffset="0" fill="none"/>

          <circle cx="100" cy="100" r="70"
            stroke="#3b82f6" strokeWidth="25"
            strokeDasharray="97 440" strokeDashoffset="-136" fill="none"/>

          <circle cx="100" cy="100" r="70"
            stroke="#60a5fa" strokeWidth="25"
            strokeDasharray="84 440" strokeDashoffset="-233" fill="none"/>

          <circle cx="100" cy="100" r="70"
            stroke="#93c5fd" strokeWidth="25"
            strokeDasharray="66 440" strokeDashoffset="-317" fill="none"/>

          <circle cx="100" cy="100" r="70"
            stroke="#eba01e" strokeWidth="25"
            strokeDasharray="35 440" strokeDashoffset="-383" fill="none"/>

          <circle cx="100" cy="100" r="70"
            stroke="#e11d48" strokeWidth="25"
            strokeDasharray="22 440" strokeDashoffset="-418" fill="none"/>

          {/* center text */}
          <text x="100" y="95" textAnchor="middle" fill="white" fontSize="18" fontWeight="bold">100%</text>
          <text x="100" y="115" textAnchor="middle" fill="gray" fontSize="10">IT Services</text>
        </svg>
      </div>

      {/* legend */}
      <div className="donut-legend">
        <div><span style={{background:"#1e3a5f"}}></span> Ops & Maintenance 31%</div>
        <div><span style={{background:"#3b82f6"}}></span> App Management 22%</div>
        <div><span style={{background:"#60a5fa"}}></span> Cloud Services 19%</div>
        <div><span style={{background:"#93c5fd"}}></span> IT Consulting 15%</div>
        <div><span style={{background:"#f59e0b"}}></span> AI/ML Services 8%</div>
        <div><span style={{background:"#e11d48"}}></span> Managed Security 5%</div>
      </div>

    </div>
  );
}

// ──────────────

function KnowMore({ setPage }) {

  const overviewRef = useRef(null);
  const growthRef   = useRef(null);
  const serviceRef  = useRef(null);
  const techRef     = useRef(null);
  const jobRef      = useRef(null);
  const compareRef  = useRef(null);
  const futureRef   = useRef(null);
  const [view, setView] = useState("global");

  const [scrolled, setScrolled] = useState(false);

    useEffect(() => {
    const handleScroll = () => {
        setScrolled(window.scrollY > 50);
    };

    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
    }, []);

  const scrollToSection = (ref) =>
    ref.current.scrollIntoView({ behavior: "smooth" });

  return (
    <div className="knowmore-page">

      <button className="back-btn" onClick={() => setPage("home")}>
        ← Back
      </button>

      <div className={`tabs ${scrolled ? "tabs-scrolled" : ""}`}>
        <span onClick={() => scrollToSection(overviewRef)}>Overview</span>
        <span onClick={() => scrollToSection(growthRef)}>Market Growth</span>
        <span onClick={() => scrollToSection(serviceRef)}>Services</span>
        <span onClick={() => scrollToSection(techRef)}>Tech Trends</span>
        <span onClick={() => scrollToSection(jobRef)}>Jobs</span>
        <span onClick={() => scrollToSection(compareRef)}>Comparison</span>
        <span onClick={() => scrollToSection(futureRef)}>Future</span>
      </div>

      {/* ── OVERVIEW ── */}
      <section ref={overviewRef} className="section">
  <h2>Industry Overview</h2>

  {/* TOGGLE */}
  <div className="toggle">
    <button
      className={view === "global" ? "active" : ""}
      onClick={() => setView("global")}
    >
      🌐 Global Market
    </button>

    <button
      className={view === "india" ? "active" : ""}
      onClick={() => setView("india")}
    >
      🇮🇳 Indian Market
    </button>
  </div>

  {/* GLOBAL */}
  {view === "global" && (
    <>
      <p className="section-text">
        The global IT services industry is experiencing steady growth driven by AI adoption, cloud computing, cybersecurity demand, and digital transformation initiatives. According to Fortune Business Insights, the global IT services market is valued at USD 1.43 trillion in 2025 and is projected to reach USD 2.64 trillion by 2034, growing at a ~7.1% CAGR.<br /><br />
        Similarly, Grand View Research estimates the market will grow from ~USD 1.65 trillion in 2025 to ~USD 3.29 trillion by 2033, indicating strong long-term demand fueled by AI, automation, cloud, and data analytics.<br /><br />
        Data from Statista highlights continuous revenue growth across IT services segments including IT consulting, outsourcing, infrastructure services, and managed services worldwide.
      </p>

      <div className="analytics-block">
        <div className="analytics-title">Global Segment Breakdown (Approx. Share)</div>
        <ProgressBar label="Operations & Maintenance" value="32%" pct={32} />
        <ProgressBar label="IT Outsourcing" value="27%" pct={27} />
        <ProgressBar label="Cloud & Infrastructure" value="20%" pct={20} />
        <ProgressBar label="Application Management" value="13%" pct={13} />
        <ProgressBar label="AI / ML Services" value="8%" pct={8} highlight />
      </div>
    </>
  )}

  {/* INDIAN */}
  {view === "india" && (
    <>
      <p className="section-text">
        India remains one of the fastest-growing IT services markets globally. According to India Brand Equity Foundation, India's IT sector continues to expand due to digital transformation, global outsourcing demand, and strong talent availability. IT spending in India is expected to surpass USD 160 billion, with strong demand in AI, cloud computing, cybersecurity, and enterprise software.<br /><br />
        Research from Grand View Research further projects India's IT services market to grow from ~USD 90.2 billion in 2025 to ~USD 232.2 billion by 2033, with a ~12.4% CAGR, significantly higher than the global average.
      </p>

      <div className="insight-box">
        <span className="insight-pill">Growth Insight</span>
        India is set to <strong>2.5× its IT services market</strong> by 2033, growing faster than any other major economy in this sector.
      </div>
    </>
  )}
</section>

      {/* ── MARKET GROWTH ── */}
      <section ref={growthRef} className="section">
        <h2>Market Size &amp; Growth</h2>

        <p className="section-text">
          Key growth drivers identified across reports from Grand View Research and Fortune Business Insights:
        </p>

        <div className="analytics-block" style={{ width: "100%", maxWidth: 620 }}>
          <div className="analytics-title">Top Drivers — Relative Impact</div>
          <ProgressBar label="1. Cloud Adoption Across Enterprises"    value="94%" pct={94} highlight />
          <ProgressBar label="2. AI &amp; Automation Integration"       value="88%" pct={88} highlight />
          <ProgressBar label="3. Cybersecurity Demand Surge"           value="82%" pct={82} />
          <ProgressBar label="4. Data Analytics &amp; Big Data"        value="74%" pct={74} />
          <ProgressBar label="5. IoT &amp; Digital Transformation"     value="65%" pct={65} />
          <ProgressBar label="6. Managed IT Services Expansion"        value="58%" pct={58} />
        </div>

        <div className="insight-box" style={{ marginTop: 28 }}>
          <span className="insight-pill">Key Takeaway</span>
          Cloud and AI together account for the dominant share of new IT services spending, reshaping job roles and creating demand for specialized skill sets.
        </div>
      </section>

    {/* ── SERVICES ── */}
      <section ref={serviceRef} className="section">
        <h2>Service Segment Insights</h2>

        <p className="section-text">
        According to industry segmentation data compiled in the Xtranet India IT services industry report:
        </p>

    <div className="services-layout">

    {/* LEFT: Progress Bars */}
    <div className="analytics-block" style={{ maxWidth: 620 }}>
      <div className="analytics-title">Segment Share & Momentum</div>
      <ProgressBar label="Operations & Maintenance" value="32% share" pct={32} />
      <ProgressBar label="Application Management" value="21% share" pct={21} />
      <ProgressBar label="Cloud Deployment Services" value="18% share" pct={18} />
      <ProgressBar label="Managed Services" value="16% share" pct={16} />
      <ProgressBar label="AI / ML Services" value="13% share — fastest growing" pct={13} highlight />
    </div>

    {/* RIGHT: DONUT */}
    <DonutChart />

    </div>

    <div className="insight-box" style={{ marginTop: 28 }}>
        <span className="insight-pill fastest">🚀 Fastest Growing</span>
        <strong>AI / ML Services</strong> — projected to double its segment share by 2028.
    </div>

    <p className="section-text" style={{ marginTop: 24 }}>
        This indicates increasing demand for DevOps, cloud engineers, AI engineers, and IT consultants.
    </p>
    </section>


      {/* ── TECH TRENDS ── */}
      <section ref={techRef} className="section">
        <h2>Emerging Technology Trends</h2>

        <p className="section-text">
          Reports from Grand View Research and Statista identify the following emerging IT service trends:
        </p>

        <div className="tech-grid">
          {[
            { name: "Artificial Intelligence Services",   tag: "high-growth",  type: "high" },
            { name: "Cloud Computing &amp; Migration",    tag: "high-growth",  type: "high" },
            { name: "Cybersecurity Services",             tag: "high-growth",  type: "high" },
            { name: "Data Analytics &amp; BI",           tag: "maturing",     type: "mature" },
            { name: "Automation &amp; RPA",              tag: "emerging",     type: "emerging" },
            { name: "IoT Services",                       tag: "emerging",     type: "emerging" },
            { name: "DevOps &amp; Platform Engineering",  tag: "established",  type: "stable" },
          ].map(({ name, tag, type }) => (
            <div key={name} className="tech-row">
              <span dangerouslySetInnerHTML={{ __html: name }} />
              <Tag label={tag} type={type} />
            </div>
          ))}
        </div>

        <div className="insight-box" style={{ marginTop: 28 }}>
          <span className="insight-pill">Trend Insight</span>
          AI, Cloud, and Cybersecurity are converging into a single high-growth cluster, expected to represent over 55% of new IT services revenue by 2030.
        </div>
      </section>

      {/* ── JOBS ── */}
      <section ref={jobRef} className="section">
        <h2>Job Market &amp; Demand Indicators</h2>

        <div className="badge-row">
          <StatBadge value="+22%" label="YoY Hiring Growth"    sub="Cloud &amp; AI roles (2024–25)" />
          <StatBadge value="↑38%" label="Cybersecurity Demand" sub="vs prior year"                  />
          <StatBadge value="$18–28/hr" label="Avg. Freelance Rate" sub="Global IT outsourcing"      />
        </div>

        <p className="section-text" style={{ marginTop: 24 }}>
          Growth in IT services directly correlates with job demand. According to India Brand Equity Foundation:
        </p>

        <ul>
          <li>India remains the largest IT outsourcing destination</li>
          <li>Enterprise digital transformation accelerating hiring</li>
          <li>Cloud &amp; AI roles fastest growing</li>
          <li>Cybersecurity demand increasing across sectors</li>
        </ul>

        <p className="section-text" style={{ marginTop: 20 }}>
          Industry outlook from Fortune Business Insights also indicates strong hiring demand in:
        </p>

        <ul>
          <li>Software development</li>
          <li>Cloud engineering</li>
          <li>Data science</li>
          <li>Cybersecurity</li>
        </ul>

        <div className="insight-box" style={{ marginTop: 24 }}>
          <span className="insight-pill">Salary Trend</span>
          AI and cloud engineering roles in India saw median salary growth of <strong>~18–24%</strong> in 2024, outpacing traditional software development roles by 2×.
        </div>
      </section>

      {/* ── COMPARISON ── */}
      <section ref={compareRef} className="section">
        <h2>Global vs India Comparison</h2>

        <div className="compare-table-wrap">
          <table className="compare-table">
            <thead>
              <tr>
                <th>Metric</th>
                <th>Global</th>
                <th className="india-col">India 🇮🇳</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Market Size (2025)</td>
                <td>~$1.4T USD</td>
                <td className="india-col">~$90B USD</td>
              </tr>
              <tr>
                <td>Forecast (2033–34)</td>
                <td>~$2.6T USD</td>
                <td className="india-col">~$232B USD</td>
              </tr>
              <tr>
                <td>CAGR</td>
                <td>~7–8%</td>
                <td className="india-col india-highlight">~12.4% ↑</td>
              </tr>
              <tr>
                <td>Growth Speed</td>
                <td>Moderate</td>
                <td className="india-col india-highlight">Fastest Growing</td>
              </tr>
              <tr>
                <td>Key Driver</td>
                <td>Cloud &amp; Enterprise AI</td>
                <td className="india-col">Outsourcing + AI talent</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div className="analytics-block" style={{ marginTop: 32, width: "100%", maxWidth: 560 }}>
          <div className="analytics-title">CAGR Visual Comparison</div>
          <ProgressBar label="Global CAGR" value="7.1%" pct={40} />
          <ProgressBar label="India CAGR"  value="12.4%" pct={70} highlight />
        </div>

        <div className="insight-box" style={{ marginTop: 28 }}>
          <span className="insight-pill">Key Insight</span>
          India's CAGR is <strong>1.7× the global rate</strong>, making it the most attractive IT services growth market globally for the next decade.
        </div>
      </section>

      {/* ── FUTURE ── */}
      <section ref={futureRef} className="section">
  <h2>Future Outlook</h2>

  <p className="section-text center">
    The 2025–2035 decade will be defined by AI-native IT services, sovereign cloud mandates,
    and India emerging as a global innovation hub.
  </p>


  {/* CARDS */}
  <div className="future-grid">


   {/*Card-1 */}   
  <div className="future-col">
  <span className="year-tag">2025–2026</span>

  <div className="future-card">
    <h3>AI Industrialization</h3>
    <p>GenAI moves from pilot to production</p>

    <div className="tags">
      <span>GenAI at Scale</span>
      <span>AI Agents</span>
      <span>Enterprise LLMs</span>
    </div>
  </div>

  <div className="future-stat">
    <strong>$3T+</strong>
    <span>Global IT Market</span>
  </div>
</div>

{/*Card-2 */}  
    <div className="future-col">
    <span className="year-tag">2027–2028</span>

    <div className="future-card">
        <h3>Could-Native Dominance</h3>
        <p>80%+ workloads become cloud-native. Multi-cloud and FinOps become standard.</p>

        <div className="tags">
            <span>Multi-Cloud</span>
            <span>FinOps</span>
            <span>Edge</span>
        </div>
    </div>

    <div className="future-stat">
        <strong>$300B+</strong>
        <span>India Market</span>
    </div>
</div>

{/*Card-3 */}  
    <div className="future-col">
    <span className="year-tag">2029–2030</span>

    <div className="future-card">
        <h3>Autonomous IT Ops</h3>
        <p>AIOps reduces manual work by 60%. Market crosses $2.3T.</p>

        <div className="tags">
            <span>AIOps</span>
            <span>Quantum</span>
            <span>Self-Healing</span>
        </div>
    </div>

    <div className="future-stat">
        <strong>6M+</strong>
        <span>IT Professionals</span>
    </div>
</div>

{/*Card-4*/}  
    <div className="future-col">
    <span className="year-tag">2031–2035</span>

    <div className="future-card">
        <h3>Post-Cloud Era</h3>
        <p>Global IT crosses $3T. India reaches $300B+. AI-first delivery replaces outsourcing.</p>

        <div className="tags">
            <span>AI-Native</span>
            <span>Quantum</span>
            <span>$3T Market</span>
        </div>
    </div>

    <div className="future-stat">
        <strong>60%</strong>
        <span>AI Skill Roles</span>
    </div>
</div>

</div>
</section>

    </div>
  );
}

export default KnowMore;
