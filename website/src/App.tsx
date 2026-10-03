import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';

// Public Layout & Pages
import { PublicLayout } from './components/layout/PublicLayout';
import { HomePage } from './pages/public/HomePage';
import { FeaturesPage } from './pages/public/FeaturesPage';
import { PricingPage } from './pages/public/PricingPage';
import { AboutPage } from './pages/public/AboutPage';
import { ContactPage } from './pages/public/ContactPage';
import { ResourcesHubPage } from './pages/public/ResourcesHubPage';
import { BlogPage } from './pages/public/BlogPage';
import { GuidesPage } from './pages/public/GuidesPage';
import { HelpCenterPage } from './pages/public/HelpCenterPage';
import { LoginPage } from './pages/public/LoginPage';
import { SignupPage } from './pages/public/SignupPage';

// App Layout & Pages
import { AppLayout } from './components/layout/AppLayout';
import { DashboardPage } from './pages/app/DashboardPage';
import { ProjectsPage } from './pages/app/ProjectsPage';
import { ProjectDetailPage } from './pages/app/ProjectDetailPage';
import { ProjectTasksPage } from './pages/app/ProjectTasksPage';
import { ProjectTeamPage } from './pages/app/ProjectTeamPage';
import { ProjectFilesPage } from './pages/app/ProjectFilesPage';
import { CalendarPage } from './pages/app/CalendarPage';
import { TasksPage } from './pages/app/TasksPage';
import { TeamPage } from './pages/app/TeamPage';
import { MessagesPage } from './pages/app/MessagesPage';
import { ReportsPage } from './pages/app/ReportsPage';
import { ProductivityReportPage } from './pages/app/ProductivityReportPage';
import { ProjectReportPage } from './pages/app/ProjectReportPage';
import { BillingPage } from './pages/app/BillingPage';

// Settings Sub-Layout & Pages
import { SettingsLayout } from './components/layout/SettingsLayout';
import { ProfileSettingsPage } from './pages/app/settings/ProfileSettingsPage';
import { AccountSettingsPage } from './pages/app/settings/AccountSettingsPage';
import { NotificationSettingsPage } from './pages/app/settings/NotificationSettingsPage';
import { SecuritySettingsPage } from './pages/app/settings/SecuritySettingsPage';
import { ChatWidget } from './components/chat';

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public Routes with Marketing Layout */}
          <Route element={<PublicLayout />}>
            <Route path="/" element={<HomePage />} />
            <Route path="/features" element={<FeaturesPage />} />
            <Route path="/pricing" element={<PricingPage />} />
            <Route path="/about" element={<AboutPage />} />
            <Route path="/contact" element={<ContactPage />} />
            <Route path="/resources" element={<ResourcesHubPage />} />
            <Route path="/resources/blog" element={<BlogPage />} />
            <Route path="/resources/guides" element={<GuidesPage />} />
            <Route path="/resources/help" element={<HelpCenterPage />} />
          </Route>

          {/* Standalone Auth Pages */}
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignupPage />} />

          {/* Authenticated Workspace Application Routes */}
          <Route path="/app" element={<AppLayout />}>
            <Route index element={<Navigate to="/app/dashboard" replace />} />
            <Route path="dashboard" element={<DashboardPage />} />
            <Route path="projects" element={<ProjectsPage />} />
            <Route path="projects/:projectId" element={<ProjectDetailPage />} />
            <Route path="projects/:projectId/tasks" element={<ProjectTasksPage />} />
            <Route path="projects/:projectId/team" element={<ProjectTeamPage />} />
            <Route path="projects/:projectId/files" element={<ProjectFilesPage />} />
            <Route path="calendar" element={<CalendarPage />} />
            <Route path="tasks" element={<TasksPage />} />
            <Route path="team" element={<TeamPage />} />
            <Route path="messages" element={<MessagesPage />} />
            
            {/* Reports */}
            <Route path="reports" element={<ReportsPage />} />
            <Route path="reports/productivity" element={<ProductivityReportPage />} />
            <Route path="reports/project" element={<ProjectReportPage />} />

            {/* Settings Sub-Routes */}
            <Route path="settings" element={<SettingsLayout />}>
              <Route index element={<Navigate to="/app/settings/profile" replace />} />
              <Route path="profile" element={<ProfileSettingsPage />} />
              <Route path="account" element={<AccountSettingsPage />} />
              <Route path="notifications" element={<NotificationSettingsPage />} />
              <Route path="security" element={<SecuritySettingsPage />} />
            </Route>

            {/* Billing */}
            <Route path="billing" element={<BillingPage />} />
          </Route>

          {/* Catch-all Wildcard Route */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>

        {/* Global Website Assistant Chat Widget */}
        <ChatWidget />
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
