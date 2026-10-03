export interface User {
  id: string;
  name: string;
  email: string;
  role: string;
  department: string;
  avatar: string;
  title: string;
  status: 'active' | 'busy' | 'away' | 'offline';
  phone?: string;
  location?: string;
  joinedDate?: string;
  bio?: string;
}

export type TaskStatus = 'todo' | 'in_progress' | 'in_review' | 'done';
export type TaskPriority = 'low' | 'medium' | 'high' | 'urgent';

export interface Task {
  id: string;
  projectId: string;
  projectName?: string;
  title: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  assignee: User;
  reporter?: User;
  dueDate: string;
  estimatedHours?: number;
  completedHours?: number;
  tags: string[];
  createdAt: string;
}

export interface ProjectFile {
  id: string;
  projectId: string;
  name: string;
  size: string;
  type: 'figma' | 'pdf' | 'code' | 'doc' | 'sheet' | 'image' | 'archive';
  uploadedBy: User;
  uploadedAt: string;
  downloadUrl?: string;
}

export interface ProjectActivity {
  id: string;
  projectId: string;
  user: User;
  action: string;
  target: string;
  timestamp: string;
}

export interface Project {
  id: string;
  slug: string;
  name: string;
  category: string;
  description: string;
  status: 'planning' | 'in_progress' | 'in_review' | 'completed' | 'on_hold';
  progress: number;
  startDate: string;
  dueDate: string;
  manager: User;
  members: User[];
  tags: string[];
  budget?: string;
  client?: string;
  keyObjectives: string[];
}

export interface Message {
  id: string;
  sender: User;
  content: string;
  timestamp: string;
  channelId?: string;
  attachments?: string[];
}

export interface Channel {
  id: string;
  name: string;
  description: string;
  isPrivate: boolean;
  memberCount: number;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  timestamp: string;
  read: boolean;
  type: 'task' | 'mention' | 'project' | 'security' | 'billing';
  link: string;
}

export interface Invoice {
  id: string;
  date: string;
  amount: string;
  status: 'paid' | 'pending' | 'failed';
  plan: string;
  pdfUrl: string;
}

export interface BlogPost {
  id: string;
  slug: string;
  title: string;
  excerpt: string;
  content: string;
  category: 'Engineering' | 'Product' | 'Agile' | 'Leadership';
  author: User;
  publishedAt: string;
  readTime: string;
  tags: string[];
}

export interface GuideArticle {
  id: string;
  slug: string;
  title: string;
  description: string;
  difficulty: 'Beginner' | 'Intermediate' | 'Advanced';
  duration: string;
  sections: { title: string; content: string }[];
}

export interface HelpCategory {
  id: string;
  name: string;
  description: string;
  articles: { id: string; title: string; summary: string; anchor: string }[];
}
