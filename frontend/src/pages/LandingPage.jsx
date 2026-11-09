import React from 'react';
import {
  SentraLogo,
  IconArrowRight,
  IconSearch,
  IconLock,
  IconDatabase,
  IconUploadTray,
  IconPulse,
  IconApprovalsShield,
  IconIncidentTriangle
} from '../components/common/Icons';

export const LandingPage = ({ onOpenAuth, onExploreDashboard }) => {
  return (
    <div style={{
      minHeight: '100vh',
      backgroundColor: '#050811',
      color: '#f8fafc',
      fontFamily: "'Plus Jakarta Sans', sans-serif"
    }}>
      {/* 1. TOP NAVBAR (Matches Image 1) */}
      <header style={{
        maxWidth: '1240px',
        margin: '0 auto',
        padding: '1.25rem 2rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        position: 'sticky',
        top: 0,
        zIndex: 100,
        backdropFilter: 'blur(10px)'
      }}>
        {/* Brand */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer' }}>
          <SentraLogo size={28} />
          <span style={{ fontSize: '1.25rem', fontWeight: '700', letterSpacing: '-0.02em', color: '#ffffff' }}>
            sentra
          </span>
        </div>

        {/* Center Nav Links */}
        <nav style={{ display: 'flex', alignItems: 'center', gap: '2rem' }}>
          <a href="#attack-chain" style={{ color: '#94a3b8', textDecoration: 'none', fontSize: '0.875rem', fontWeight: '500' }}>
            Attack chain
          </a>
          <a href="#how-it-works" style={{ color: '#94a3b8', textDecoration: 'none', fontSize: '0.875rem', fontWeight: '500' }}>
            How it works
          </a>
          <a href="#security" style={{ color: '#94a3b8', textDecoration: 'none', fontSize: '0.875rem', fontWeight: '500' }}>
            Security
          </a>
        </nav>

        {/* Right Auth Buttons */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
          <button
            onClick={() => onOpenAuth('login')}
            style={{
              background: 'none',
              border: 'none',
              color: '#f8fafc',
              fontSize: '0.875rem',
              fontWeight: '600',
              cursor: 'pointer'
            }}
          >
            Log in
          </button>
          <button
            onClick={() => onOpenAuth('signup')}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.4rem',
              padding: '0.55rem 1.15rem',
              borderRadius: '8px',
              border: 'none',
              background: '#2563EB',
              color: '#ffffff',
              fontSize: '0.875rem',
              fontWeight: '600',
              cursor: 'pointer',
              boxShadow: '0 4px 14px rgba(37, 99, 235, 0.4)'
            }}
          >
            Start free <IconArrowRight size={14} />
          </button>
        </div>
      </header>

      {/* 2. HERO SECTION (Matches Image 1) */}
      <section style={{
        maxWidth: '920px',
        margin: '0 auto',
        padding: '5rem 1.5rem 3rem',
        textAlign: 'center',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center'
      }}>
        {/* Pill Tag */}
        <div style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.5rem',
          padding: '0.35rem 0.85rem',
          borderRadius: '20px',
          background: 'rgba(37, 99, 235, 0.12)',
          border: '1px solid rgba(59, 130, 246, 0.25)',
          color: '#60a5fa',
          fontSize: '0.75rem',
          fontWeight: '600',
          letterSpacing: '0.06em',
          textTransform: 'uppercase',
          marginBottom: '2rem'
        }}>
          <span style={{ width: '5px', height: '5px', borderRadius: '50%', background: '#3b82f6' }} />
          AI-POWERED SECURITY ANALYSIS
        </div>

        {/* Big Heading */}
        <h1 style={{
          fontSize: '4.25rem',
          fontWeight: '800',
          lineHeight: '1.1',
          letterSpacing: '-0.035em',
          color: '#ffffff',
          margin: 0
        }}>
          Turn network noise into<br />
          <span style={{
            background: 'linear-gradient(180deg, #93c5fd 0%, #60a5fa 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent'
          }}>
            defensible decisions.
          </span>
        </h1>

        {/* Subheading */}
        <p style={{
          fontSize: '1.15rem',
          color: '#94a3b8',
          lineHeight: '1.6',
          maxWidth: '680px',
          margin: '1.75rem 0 2.5rem'
        }}>
          Sentra connects isolated signals into complete attack stories—so analysts understand what happened, why it matters, and what to do next.
        </p>

        {/* Hero CTAs */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', marginBottom: '3.5rem' }}>
          <button
            onClick={onExploreDashboard}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.85rem 1.75rem',
              borderRadius: '8px',
              border: 'none',
              background: '#2563EB',
              color: '#ffffff',
              fontSize: '0.95rem',
              fontWeight: '600',
              cursor: 'pointer',
              boxShadow: '0 6px 20px rgba(37, 99, 235, 0.45)'
            }}
          >
            Explore demo dashboard <IconArrowRight size={16} />
          </button>

          <a
            href="#how-it-works"
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.35rem',
              color: '#94a3b8',
              textDecoration: 'none',
              fontSize: '0.95rem',
              fontWeight: '500'
            }}
          >
            See how it works +
          </a>
        </div>

        {/* Social Proof Avatars */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
          <div style={{ display: 'flex' }}>
            {['AK', 'JM', 'SK'].map((initials, idx) => (
              <div
                key={idx}
                style={{
                  width: '28px',
                  height: '28px',
                  borderRadius: '50%',
                  background: '#1e293b',
                  border: '2px solid #050811',
                  color: '#94a3b8',
                  fontSize: '0.65rem',
                  fontWeight: '700',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginLeft: idx === 0 ? 0 : '-6px'
                }}
              >
                {initials}
              </div>
            ))}
          </div>
          <div style={{ textAlign: 'left' }}>
            <div style={{ fontSize: '0.8rem', fontWeight: '700', color: '#f8fafc' }}>
              Built for analysts, not algorithms
            </div>
            <div style={{ fontSize: '0.75rem', color: '#64748b' }}>
              Every action requires human approval.
            </div>
          </div>
        </div>
      </section>

      {/* 3. SECTION: ONE ATTACK · FOUR SIGNALS (Matches Image 1) */}
      <section id="attack-chain" style={{
        maxWidth: '1100px',
        margin: '3rem auto 6rem',
        padding: '0 1.5rem'
      }}>
        {/* Section Header */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-end',
          marginBottom: '2rem'
        }}>
          <div>
            <div style={{ fontSize: '0.75rem', fontWeight: '700', color: '#3b82f6', letterSpacing: '0.08em', textTransform: 'uppercase', marginBottom: '0.5rem' }}>
              ONE ATTACK · FOUR SIGNALS
            </div>
            <h2 style={{ fontSize: '2.25rem', fontWeight: '800', color: '#f8fafc', margin: 0, letterSpacing: '-0.02em' }}>
              See the story, not the alerts.
            </h2>
          </div>
          <p style={{ maxWidth: '340px', fontSize: '0.875rem', color: '#94a3b8', margin: 0, lineHeight: '1.5', textAlign: 'right' }}>
            Sentra correlates events across time and infrastructure to reconstruct the full attack path.
          </p>
        </div>

        {/* Incident Interactive Box */}
        <div style={{
          background: '#090e1c',
          border: '1px solid #1e293b',
          borderRadius: '16px',
          padding: '1.75rem',
          boxShadow: '0 20px 40px rgba(0, 0, 0, 0.4)'
        }}>
          {/* Card Top Row */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            paddingBottom: '1.25rem',
            borderBottom: '1px solid rgba(30, 41, 59, 0.6)',
            marginBottom: '1.5rem',
            fontSize: '0.8rem'
          }}>
            <span style={{ color: '#64748b', fontFamily: 'JetBrains Mono, monospace' }}>INC-2026-041</span>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#f87171', fontWeight: '600' }}>
              <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#ef4444' }} />
              Critical incident detected
            </div>
            <span style={{ color: '#94a3b8' }}>94% confidence</span>
          </div>

          {/* 4 Attack Stages in a row */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(4, 1fr)',
            gap: '1rem',
            marginBottom: '1.5rem'
          }}>
            {/* Stage 1 */}
            <div style={{
              background: '#0b1324',
              border: '1px solid #1e293b',
              borderRadius: '12px',
              padding: '1.25rem',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.85rem'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700' }}>01</span>
                <span style={{ fontSize: '0.65rem', color: '#38bdf8', background: 'rgba(56, 189, 248, 0.1)', padding: '0.15rem 0.45rem', borderRadius: '4px', fontWeight: '700' }}>RECON</span>
              </div>
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                background: 'rgba(56, 189, 248, 0.1)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#38bdf8'
              }}>
                <IconSearch size={16} />
              </div>
              <div>
                <div style={{ fontSize: '0.95rem', fontWeight: '700', color: '#f8fafc' }}>Port scan</div>
                <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '0.2rem' }}>18,442 connection attempts</div>
                <div style={{ fontSize: '0.7rem', color: '#64748b', marginTop: '0.4rem', fontFamily: 'JetBrains Mono, monospace' }}>09:14:40</div>
              </div>
            </div>

            {/* Stage 2 */}
            <div style={{
              background: '#0b1324',
              border: '1px solid #1e293b',
              borderRadius: '12px',
              padding: '1.25rem',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.85rem'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700' }}>02</span>
                <span style={{ fontSize: '0.65rem', color: '#38bdf8', background: 'rgba(56, 189, 248, 0.1)', padding: '0.15rem 0.45rem', borderRadius: '4px', fontWeight: '700' }}>ACCESS</span>
              </div>
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                background: 'rgba(56, 189, 248, 0.1)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#38bdf8'
              }}>
                <IconLock size={16} />
              </div>
              <div>
                <div style={{ fontSize: '0.95rem', fontWeight: '700', color: '#f8fafc' }}>SSH brute force</div>
                <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '0.2rem' }}>327 failed authentications</div>
                <div style={{ fontSize: '0.7rem', color: '#64748b', marginTop: '0.4rem', fontFamily: 'JetBrains Mono, monospace' }}>09:16:18</div>
              </div>
            </div>

            {/* Stage 3 */}
            <div style={{
              background: '#0b1324',
              border: '1px solid #1e293b',
              borderRadius: '12px',
              padding: '1.25rem',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.85rem'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700' }}>03</span>
                <span style={{ fontSize: '0.65rem', color: '#38bdf8', background: 'rgba(56, 189, 248, 0.1)', padding: '0.15rem 0.45rem', borderRadius: '4px', fontWeight: '700' }}>EXPLOIT</span>
              </div>
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                background: 'rgba(56, 189, 248, 0.1)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#38bdf8'
              }}>
                <IconDatabase size={16} color="#38bdf8" />
              </div>
              <div>
                <div style={{ fontSize: '0.95rem', fontWeight: '700', color: '#f8fafc' }}>SQL injection</div>
                <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '0.2rem' }}>Payload matched signature</div>
                <div style={{ fontSize: '0.7rem', color: '#64748b', marginTop: '0.4rem', fontFamily: 'JetBrains Mono, monospace' }}>09:22:11</div>
              </div>
            </div>

            {/* Stage 4 */}
            <div style={{
              background: '#0b1324',
              border: '1px solid #1e293b',
              borderRadius: '12px',
              padding: '1.25rem',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.85rem'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700' }}>04</span>
                <span style={{ fontSize: '0.65rem', color: '#38bdf8', background: 'rgba(56, 189, 248, 0.1)', padding: '0.15rem 0.45rem', borderRadius: '4px', fontWeight: '700' }}>EXFIL</span>
              </div>
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                background: 'rgba(56, 189, 248, 0.1)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#38bdf8'
              }}>
                <IconUploadTray size={16} color="#38bdf8" />
              </div>
              <div>
                <div style={{ fontSize: '0.95rem', fontWeight: '700', color: '#f8fafc' }}>Large outbound transfer</div>
                <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '0.2rem' }}>2.4 GB to unknown host</div>
                <div style={{ fontSize: '0.7rem', color: '#64748b', marginTop: '0.4rem', fontFamily: 'JetBrains Mono, monospace' }}>09:27:55</div>
              </div>
            </div>
          </div>

          {/* Card Footer */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            paddingTop: '1rem',
            borderTop: '1px solid rgba(30, 41, 59, 0.6)',
            fontSize: '0.85rem'
          }}>
            <div style={{ color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span style={{ color: '#38bdf8' }}>✦</span>
              <span><strong>Sentra insight:</strong> These events share a source and form a coherent 13-minute attack sequence.</span>
            </div>
            <button
              onClick={onExploreDashboard}
              style={{
                background: 'none',
                border: 'none',
                color: '#38bdf8',
                fontWeight: '600',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '0.35rem'
              }}
            >
              View incident <IconArrowRight size={14} />
            </button>
          </div>
        </div>
      </section>

      {/* 4. SECTION: FROM LOGS TO CLARITY (Matches Image 2) */}
      <section id="how-it-works" style={{
        maxWidth: '1000px',
        margin: '0 auto 6rem',
        padding: '0 1.5rem',
        textAlign: 'center'
      }}>
        <div style={{ fontSize: '0.75rem', fontWeight: '700', color: '#3b82f6', letterSpacing: '0.08em', textTransform: 'uppercase', marginBottom: '0.5rem' }}>
          FROM LOGS TO CLARITY
        </div>
        <h2 style={{ fontSize: '2.5rem', fontWeight: '800', color: '#f8fafc', margin: 0, letterSpacing: '-0.02em' }}>
          Six steps. One complete picture.
        </h2>
        <p style={{ fontSize: '1rem', color: '#94a3b8', marginTop: '0.75rem', marginBottom: '3rem' }}>
          Upload your network flow data and let Sentra connect the dots.
        </p>

        {/* 6-Grid Box */}
        <div style={{
          border: '1px solid #1e293b',
          borderRadius: '16px',
          background: '#070c18',
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          overflow: 'hidden'
        }}>
          {[
            {
              num: '01',
              title: 'Ingest',
              desc: 'Upload CICIDS2017-style CSV network logs.',
              icon: IconUploadTray
            },
            {
              num: '02',
              title: 'Detect',
              desc: 'Surface anomalous behavior across every flow.',
              icon: IconPulse
            },
            {
              num: '03',
              title: 'Classify',
              desc: 'Identify attack types with confidence scores.',
              icon: IconApprovalsShield
            },
            {
              num: '04',
              title: 'Correlate',
              desc: 'Connect related events into one incident.',
              icon: IconIncidentTriangle
            },
            {
              num: '05',
              title: 'Explain',
              desc: 'See exactly which signals drove each finding.',
              icon: IconPulse
            },
            {
              num: '06',
              title: 'Decide',
              desc: 'Review evidence and approve the next action.',
              icon: IconApprovalsShield
            }
          ].map((step, idx) => {
            const Icon = step.icon;
            return (
              <div
                key={idx}
                style={{
                  padding: '2.25rem 1.75rem',
                  textAlign: 'left',
                  borderRight: (idx % 3 !== 2) ? '1px solid #1e293b' : 'none',
                  borderBottom: idx < 3 ? '1px solid #1e293b' : 'none',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '1rem'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: '8px',
                    background: 'rgba(37, 99, 235, 0.1)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#3b82f6'
                  }}>
                    <Icon size={16} />
                  </div>
                  <span style={{ fontSize: '0.85rem', fontWeight: '700', color: '#475569' }}>
                    {step.num}
                  </span>
                </div>
                <div>
                  <h3 style={{ fontSize: '1.1rem', fontWeight: '700', color: '#f8fafc', margin: 0 }}>
                    {step.title}
                  </h3>
                  <p style={{ fontSize: '0.85rem', color: '#94a3b8', margin: '0.4rem 0 0', lineHeight: '1.5' }}>
                    {step.desc}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* 5. CALL TO ACTION: YOUR JUDGMENT STAYS IN CONTROL (Matches Image 2) */}
      <section id="security" style={{
        maxWidth: '840px',
        margin: '0 auto 6rem',
        padding: '0 1.5rem'
      }}>
        <div style={{
          background: 'linear-gradient(180deg, #0d172e 0%, #080d19 100%)',
          border: '1px solid #1e293b',
          borderRadius: '20px',
          padding: '4rem 2.5rem',
          textAlign: 'center',
          boxShadow: '0 20px 50px rgba(0, 0, 0, 0.5)'
        }}>
          <div style={{
            width: '44px',
            height: '44px',
            borderRadius: '10px',
            background: 'rgba(56, 189, 248, 0.1)',
            border: '1px solid rgba(56, 189, 248, 0.2)',
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#38bdf8',
            marginBottom: '1.5rem'
          }}>
            <IconLock size={20} />
          </div>

          <h2 style={{ fontSize: '2.5rem', fontWeight: '800', color: '#f8fafc', margin: 0, letterSpacing: '-0.02em' }}>
            Your judgment stays in control.
          </h2>

          <p style={{
            fontSize: '1rem',
            color: '#94a3b8',
            maxWidth: '560px',
            margin: '1.25rem auto 2.25rem',
            lineHeight: '1.6'
          }}>
            Sentra recommends actions. It never executes them. Every decision is human-approved, time-stamped, and auditable.
          </p>

          <button
            onClick={onExploreDashboard}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.85rem 2rem',
              borderRadius: '8px',
              border: 'none',
              background: '#2563EB',
              color: '#ffffff',
              fontSize: '0.95rem',
              fontWeight: '600',
              cursor: 'pointer',
              boxShadow: '0 6px 20px rgba(37, 99, 235, 0.45)'
            }}
          >
            Start analyzing <IconArrowRight size={16} />
          </button>
        </div>
      </section>

      {/* 6. FOOTER (Matches Image 2) */}
      <footer style={{
        borderTop: '1px solid #1e293b',
        padding: '2rem 3rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        fontSize: '0.85rem',
        color: '#64748b',
        maxWidth: '1240px',
        margin: '0 auto'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <SentraLogo size={22} />
            <span style={{ fontWeight: '700', color: '#f8fafc' }}>sentra</span>
          </div>
          <span>Explainable security intelligence for modern teams.</span>
        </div>
        <div>
          &copy; 2026 Sentra Labs &bull; Prototype
        </div>
      </footer>
    </div>
  );
};

