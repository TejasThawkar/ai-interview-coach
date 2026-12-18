
import { Routes, Route } from 'react-router-dom'
import AppLayout from '../components/layout/AppLayout'
import DashboardPage from '../pages/DashboardPage'
import InterviewSetupPage from '../pages/InterviewSetupPage'
import InterviewSessionPage from '../pages/InterviewSessionPage'
import EvaluationSummaryPage from '../pages/EvaluationSummaryPage'
import InterviewHistoryPage from '../pages/InterviewHistoryPage'
import EvaluationsPage from '../pages/EvaluationsPage'
import LearningRoadmapPage from '../pages/LearningRoadmapPage'
import GuidedLearningPage from '../pages/GuidedLearningPage'
import KnowledgeBasePage from '../pages/KnowledgeBasePage'
import SettingsPage from '../pages/SettingsPage'

function PlaceholderPage({ title }: { title: string }) {
  return (
    <div className="space-y-3">
      <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
        {title}
      </h1>
      <p className="text-sm text-slate-500 dark:text-slate-400">
        This section is under development.
      </p>
    </div>
  )
}

export default function AppRoutes() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/interview" element={<InterviewSetupPage />} />
        <Route path="/interview/:interviewId" element={<InterviewSessionPage />} />
        <Route path="/evaluations" element={<EvaluationsPage />} />
        <Route path="/evaluations/:interviewId" element={<EvaluationSummaryPage />} />
        <Route path="/history" element={<InterviewHistoryPage />} />
        <Route path="/roadmap" element={<LearningRoadmapPage />} />
        <Route path="/learning" element={<GuidedLearningPage />} />
        <Route path="/knowledge-base" element={<KnowledgeBasePage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="*" element={<PlaceholderPage title="Page Not Found" />} />
      </Route>
    </Routes>
  )
}
