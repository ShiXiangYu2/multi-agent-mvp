import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { ErrorBoundary } from './components/common/ErrorBoundary';
import AuthGuard from './components/auth/AuthGuard';
import AppLayout from './components/layout/AppLayout';
import Login from './pages/Login';
import Workbench from './pages/Workbench';
import Dashboard from './pages/Dashboard';
import AgentList from './pages/AgentList';
import AgentForm from './pages/AgentForm';
import AgentChat from './pages/AgentChat';
import KnowledgeBase from './pages/KnowledgeBase';
import Settings from './pages/Settings';
import CustomerCompanyList from './pages/CustomerCompanyList';
import CustomerCompanyDetail from './pages/CustomerCompanyDetail';
import ServiceOrderCenter from './pages/ServiceOrderCenter';
import MaterialCenter from './pages/MaterialCenter';
import KnowledgeAssistant from './pages/KnowledgeAssistant';
import ReportCenter from './pages/ReportCenter';
import BusinessWorkbench from './pages/BusinessWorkbench';
import ClientPortal from './pages/ClientPortal';

export default function App(): JSX.Element {
  return (
    <BrowserRouter>
      <ErrorBoundary>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/"
            element={
              <AuthGuard>
                <AppLayout />
              </AuthGuard>
            }
          >
            <Route index element={<Workbench />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="customers" element={<CustomerCompanyList />} />
            <Route path="customers/:id" element={<CustomerCompanyDetail />} />
            <Route path="orders" element={<ServiceOrderCenter />} />
            <Route path="materials" element={<MaterialCenter />} />
            <Route path="knowledge-assistant" element={<KnowledgeAssistant />} />
            <Route path="reports" element={<ReportCenter />} />
            <Route path="workbench" element={<BusinessWorkbench />} />
            <Route path="portal" element={<ClientPortal />} />
            <Route path="agents" element={<AgentList />} />
            <Route path="agents/create" element={<AgentForm />} />
            <Route path="agents/:id/edit" element={<AgentForm />} />
            <Route path="agents/:id/chat" element={<AgentChat />} />
            <Route path="knowledge" element={<KnowledgeBase />} />
            <Route path="settings" element={<Settings />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </ErrorBoundary>
    </BrowserRouter>
  );
}
