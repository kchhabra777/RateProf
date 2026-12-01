import React, { useState, useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';
import { Loader2, X, Book, Activity, FileText, Scale, Users } from 'lucide-react';
import { api } from '../api/client';
import RadialOrbitalTimeline from './ui/radial-orbital-timeline';
import { useModalA11y } from '../hooks/useModalA11y';

export const TeacherAIInsights = ({ teacherId, teacherName, onClose }) => {
  const [loading, setLoading] = useState(true);
  // 'ok' | 'no_reviews' | 'unavailable'
  const [status, setStatus] = useState(null);
  const [insights, setInsights] = useState({});
  const dialogRef = useRef(null);
  useModalA11y(dialogRef, true, onClose);

  // The dialog element is swapped once loading finishes, so move focus into the new one.
  useEffect(() => {
    if (!loading && dialogRef.current && !dialogRef.current.contains(document.activeElement)) {
      const btn = dialogRef.current.querySelector('button');
      (btn || dialogRef.current).focus({ preventScroll: true });
    }
  }, [loading]);

  useEffect(() => {
    const fetchAISummary = async () => {
      try {
        setLoading(true);
        const data = await api.getTeacherAISummary(teacherId);

        if (data?.status === 'ok' && data.summary) {
          setInsights(data.summary);
          setStatus('ok');
        } else if (data?.status === 'no_reviews') {
          setStatus('no_reviews');
        } else {
          setStatus('unavailable');
        }
      } catch (err) {
        console.error("Failed to load AI Insights", err);
        setStatus('unavailable');
      } finally {
        setLoading(false);
      }
    };

    fetchAISummary();
  }, [teacherId]);

  if (!loading && status !== 'ok') {
    const noReviews = status === 'no_reviews';
    return createPortal(
      <div className="modal-backdrop" onClick={onClose}>
        <div ref={dialogRef} role="dialog" aria-modal="true" aria-labelledby="ai-insights-title" className="modal-content" style={{ maxWidth: '420px' }} onClick={(e) => e.stopPropagation()}>
          <div className="modal-header">
            <h2 id="ai-insights-title" className="modal-title">{noReviews ? 'No reviews yet' : 'Summary unavailable'}</h2>
            <button className="btn btn-subtle" onClick={onClose} style={{ padding: '8px' }} aria-label="Close"><X size={20} /></button>
          </div>
          <p style={{ margin: 0, fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
            {noReviews
              ? `There are no student reviews for ${teacherName} to summarize yet.`
              : `An AI summary for ${teacherName} can't be generated right now. Read the student reviews directly, or try again in a few minutes.`}
          </p>
        </div>
      </div>
    , document.body);
  }

  if (loading) {
    return createPortal(
      <div className="modal-backdrop">
        <div ref={dialogRef} role="dialog" aria-modal="true" aria-labelledby="ai-insights-title" aria-busy="true" className="modal-content" style={{ maxWidth: '420px', textAlign: 'center', padding: '48px 24px', position: 'relative' }}>
          <button className="btn btn-subtle" onClick={onClose} style={{ padding: '8px', position: 'absolute', top: '12px', right: '12px' }} aria-label="Close AI insights">
            <X size={18} />
          </button>
          <Loader2 className="animate-spin" size={32} color="var(--primary)" style={{ margin: '0 auto 16px auto' }} />
          <h2 id="ai-insights-title" style={{ fontSize: '16px', fontWeight: 600, color: 'var(--text-primary)', margin: 0 }}>Analyzing Data...</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '13px', marginTop: '8px', marginBottom: 0 }}>Synthesizing student reviews for {teacherName}</p>
        </div>
      </div>
    , document.body);
  }

  return createPortal(
    <div ref={dialogRef} role="dialog" aria-modal="true" aria-labelledby="ai-insights-title" className="fade-in" style={{ position: 'fixed', inset: 0, backgroundColor: '#030712', zIndex: 9999 }}>
      {/* Header Overlay */}
      <div style={{ position: 'absolute', top: 0, left: 0, right: 0, padding: '20px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', zIndex: 1000, background: 'linear-gradient(to bottom, rgba(3,7,18,0.8) 0%, transparent 100%)' }}>
        <div>
          <h2 id="ai-insights-title" style={{ color: '#fff', fontSize: '20px', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '8px', margin: '0 0 6px 0' }}>
            <span style={{ color: '#c084fc' }}>✨ AI Synthesis:</span> {teacherName}
          </h2>
          <p style={{ color: '#94a3b8', fontSize: '13px', margin: 0 }}>Click any orbiting node to inspect AI-summarized insights across 5 core evaluation metrics.</p>
        </div>
        <button 
          onClick={onClose}
          aria-label="Close AI insights"
          style={{ background: 'rgba(255,255,255,0.1)', border: '1px solid rgba(255,255,255,0.2)', color: '#fff', borderRadius: '50%', width: '36px', height: '36px', display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: 'pointer', backdropFilter: 'blur(4px)', flexShrink: 0 }}
        >
          <X size={18} />
        </button>
      </div>

      <RadialOrbitalTimeline 
        timelineData={[
          { id: 'workload', title: 'Course Workload', icon: Book, glowColor: '#6366f1', category: 'Metric', date: 'AI summary', content: insights.workload || "No data." },
          { id: 'overall', title: 'Overall Vibe', icon: Activity, glowColor: '#10b981', category: 'Metric', date: 'AI summary', content: insights.overall || "No data." },
          { id: 'teaching', title: 'Teaching Quality', icon: FileText, glowColor: '#ec4899', category: 'Metric', date: 'AI summary', content: insights.teaching || "No data." },
          { id: 'grading', title: 'Grading & Fairness', icon: Scale, glowColor: '#0ea5e9', category: 'Metric', date: 'AI summary', content: insights.grading || "No data." },
          { id: 'approachability', title: 'Approachability', icon: Users, glowColor: '#f59e0b', category: 'Metric', date: 'AI summary', content: insights.approachability || "No data." }
        ]} 
      />
    </div>
  , document.body);
};

