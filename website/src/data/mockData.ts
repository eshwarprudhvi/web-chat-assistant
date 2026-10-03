import { User, Project, Task, ProjectFile, ProjectActivity, Channel, Message, NotificationItem, Invoice, BlogPost, GuideArticle, HelpCategory } from '../types';

export const currentUser: User = {
  id: 'usr-1',
  name: 'Alex Morgan',
  email: 'alex.morgan@workflowhub.io',
  role: 'Lead Project Director',
  department: 'Product Management',
  avatar: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&auto=format&fit=crop&q=80',
  title: 'Principal Technical Program Manager',
  status: 'active',
  phone: '+1 (555) 234-8901',
  location: 'San Francisco, CA (PST)',
  joinedDate: 'March 2023',
  bio: 'Leading agile engineering initiatives, digital transformation sprints, and cross-functional design sprints at WorkFlowHub.'
};

export const teamMembers: User[] = [
  currentUser,
  {
    id: 'usr-2',
    name: 'Sarah Chen',
    email: 'sarah.chen@workflowhub.io',
    role: 'Staff Frontend Architect',
    department: 'Engineering',
    avatar: 'https://images.unsplash.com/photo-1580489944761-15a19d654956?w=150&auto=format&fit=crop&q=80',
    title: 'Senior Frontend Tech Lead',
    status: 'active',
    phone: '+1 (555) 345-6789',
    location: 'Seattle, WA',
    joinedDate: 'January 2023',
    bio: 'Specialist in modern React ecosystems, micro-frontends, accessible UI systems, and design tokens.'
  },
  {
    id: 'usr-3',
    name: 'Marcus Brody',
    email: 'marcus.brody@workflowhub.io',
    role: 'Lead Cloud Infrastructure Architect',
    department: 'Engineering',
    avatar: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&auto=format&fit=crop&q=80',
    title: 'Principal Systems Engineer',
    status: 'busy',
    phone: '+1 (555) 456-7890',
    location: 'Austin, TX',
    joinedDate: 'November 2022',
    bio: 'Distributed systems builder, Kubernetes operator developer, and event-driven architecture enthusiast.'
  },
  {
    id: 'usr-4',
    name: 'Elena Rostova',
    email: 'elena.rostova@workflowhub.io',
    role: 'VP of Product Design',
    department: 'Product Design',
    avatar: 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=150&auto=format&fit=crop&q=80',
    title: 'Design Systems Lead',
    status: 'active',
    phone: '+1 (555) 567-8901',
    location: 'New York, NY',
    joinedDate: 'August 2023',
    bio: 'Crafting delightful, human-centered UI/UX design systems and design ops frameworks for enterprise software.'
  },
  {
    id: 'usr-5',
    name: 'David Kim',
    email: 'david.kim@workflowhub.io',
    role: 'Director of DevOps & SRE',
    department: 'Infrastructure',
    avatar: 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&auto=format&fit=crop&q=80',
    title: 'Senior Site Reliability Lead',
    status: 'away',
    phone: '+1 (555) 678-9012',
    location: 'Vancouver, Canada',
    joinedDate: 'February 2024',
    bio: 'Obsessed with high-availability pipelines, multi-region failovers, terraform automation, and observability.'
  },
  {
    id: 'usr-6',
    name: 'Rachel Patel',
    email: 'rachel.patel@workflowhub.io',
    role: 'Lead Quality Assurance Engineer',
    department: 'Engineering',
    avatar: 'https://images.unsplash.com/photo-1567532939604-b6b5b0db2604?w=150&auto=format&fit=crop&q=80',
    title: 'Head of Automated Testing',
    status: 'active',
    phone: '+1 (555) 789-0123',
    location: 'Chicago, IL',
    joinedDate: 'May 2023',
    bio: 'End-to-end test automation specialist, Playwright advocate, and continuous integration gatekeeper.'
  },
  {
    id: 'usr-7',
    name: 'Liam Johnson',
    email: 'liam.johnson@workflowhub.io',
    role: 'Agile Coach & Scrum Master',
    department: 'Operations',
    avatar: 'https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=150&auto=format&fit=crop&q=80',
    title: 'Senior Agile Operations Partner',
    status: 'active',
    phone: '+1 (555) 890-1234',
    location: 'Denver, CO',
    joinedDate: 'September 2023',
    bio: 'Facilitating high-trust sprint rituals, removing blockers, and leveling up team delivery cadence.'
  },
  {
    id: 'usr-8',
    name: 'Maya Lin',
    email: 'maya.lin@workflowhub.io',
    role: 'Product Growth & Marketing Lead',
    department: 'Growth',
    avatar: 'https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=150&auto=format&fit=crop&q=80',
    title: 'Growth Marketing Manager',
    status: 'active',
    phone: '+1 (555) 901-2345',
    location: 'Boston, MA',
    joinedDate: 'April 2024',
    bio: 'Driving SaaS product adoption, user lifecycle retention, data-driven customer funnels, and product launches.'
  },
  {
    id: 'usr-9',
    name: 'Carlos Gomez',
    email: 'carlos.gomez@workflowhub.io',
    role: 'Senior Fullstack Engineer',
    department: 'Engineering',
    avatar: 'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=150&auto=format&fit=crop&q=80',
    title: 'Fullstack Platform Developer',
    status: 'offline',
    phone: '+1 (555) 012-3456',
    location: 'Miami, FL',
    joinedDate: 'October 2023',
    bio: 'Node.js, Go microservices, GraphQL APIs, and real-time WebSocket communication infrastructure.'
  },
  {
    id: 'usr-10',
    name: 'Olivia Wang',
    email: 'olivia.wang@workflowhub.io',
    role: 'Information Security & Compliance Lead',
    department: 'Security',
    avatar: 'https://images.unsplash.com/photo-1517841905240-472988babdf9?w=150&auto=format&fit=crop&q=80',
    title: 'Principal Security Specialist',
    status: 'active',
    phone: '+1 (555) 123-4567',
    location: 'San Jose, CA',
    joinedDate: 'January 2024',
    bio: 'SOC 2 Type II compliance, zero-trust enterprise security, secrets management, and automated vulnerability scanning.'
  }
];

export const projects: Project[] = [
  {
    id: 'proj-1',
    slug: 'website-redesign',
    name: 'Website Redesign',
    category: 'Design & Frontend',
    description: 'Complete brand and digital web experience overhaul for the WorkFlowHub global marketing web portal, including new design system, interactive pricing calculator, and enterprise self-service tour.',
    status: 'in_progress',
    progress: 68,
    startDate: '2026-08-01',
    dueDate: '2026-11-15',
    manager: currentUser, // Alex Morgan is Project Manager!
    members: [currentUser, teamMembers[1], teamMembers[3], teamMembers[5], teamMembers[7]],
    tags: ['React', 'Design System', 'SEO', 'Conversion Rate', 'Responsive'],
    budget: '$45,000',
    client: 'WorkFlowHub Global Marketing',
    keyObjectives: [
      'Increase organic landing page conversion rate by 24%',
      'Achieve sub-800ms Time to First Byte and perfect 100 Lighthouse score',
      'Deploy modular typography and color tokens with seamless dark mode support',
      'Implement interactive interactive product demo sandbox'
    ]
  },
  {
    id: 'proj-2',
    slug: 'mobile-app-v2',
    name: 'Mobile Application v2.0',
    category: 'Mobile Engineering',
    description: 'Next-generation iOS and Android cross-platform client featuring offline-first local SQLite sync, push notification scheduling, biometric auth, and quick audio voice memos.',
    status: 'in_progress',
    progress: 42,
    startDate: '2026-07-15',
    dueDate: '2026-12-01',
    manager: teamMembers[1], // Sarah Chen
    members: [teamMembers[1], teamMembers[2], teamMembers[8], teamMembers[5]],
    tags: ['React Native', 'Offline-First', 'iOS', 'Android', 'Mobile UX'],
    budget: '$80,000',
    client: 'Mobile Growth Initiative',
    keyObjectives: [
      'Enable full offline task creation and local background reconciliation',
      'Reduce cold app startup duration to under 1.2 seconds',
      'Deliver custom haptic feedback and fluid gesture navigation'
    ]
  },
  {
    id: 'proj-3',
    slug: 'brand-identity-refresh',
    name: 'Brand Identity & Design System',
    category: 'Creative Ops',
    description: 'Comprehensive brand refresh including typography guidelines, vector icon sets, 3D asset generation pipeline, illustration library, and enterprise sales deck templates.',
    status: 'in_review',
    progress: 90,
    startDate: '2026-06-01',
    dueDate: '2026-10-20',
    manager: teamMembers[3], // Elena Rostova
    members: [teamMembers[3], currentUser, teamMembers[7]],
    tags: ['Branding', 'Figma', 'Tokens', 'Guidelines', 'Asset Pack'],
    budget: '$28,000',
    client: 'Executive Brand Council',
    keyObjectives: [
      'Publish unified multi-platform Figma component library version 3.0',
      'Establish brand voice guidelines across all marketing touchpoints',
      'Produce 40+ branded 3D isometric iconography assets'
    ]
  },
  {
    id: 'proj-4',
    slug: 'q3-cloud-migration',
    name: 'Q3 Multi-Cloud Infrastructure Migration',
    category: 'Cloud & Infrastructure',
    description: 'Migrating legacy monolith background workers to auto-scaling Kubernetes clusters in AWS us-east-1 and eu-central-1 with zero downtime database replica failover.',
    status: 'planning',
    progress: 25,
    startDate: '2026-09-01',
    dueDate: '2026-12-20',
    manager: teamMembers[4], // David Kim
    members: [teamMembers[4], teamMembers[2], teamMembers[9]],
    tags: ['AWS', 'Kubernetes', 'Terraform', 'Zero-Downtime', 'PostgreSQL'],
    budget: '$110,000',
    client: 'Infrastructure & SecOps Group',
    keyObjectives: [
      'Achieve 99.99% uptime SLA with active-passive multi-region failover',
      'Reduce monthly compute spend by 28% through Karpenter auto-scaling',
      'Implement strict mutual TLS across all internal microservice calls'
    ]
  },
  {
    id: 'proj-5',
    slug: 'customer-portal-revamp',
    name: 'Customer Self-Service Portal Revamp',
    category: 'Product Engineering',
    description: 'Revamping enterprise customer billing, organization user provisioning, SAML single sign-on configuration, and support ticket management portal.',
    status: 'completed',
    progress: 100,
    startDate: '2026-04-10',
    dueDate: '2026-08-30',
    manager: teamMembers[2], // Marcus Brody
    members: [teamMembers[2], currentUser, teamMembers[8], teamMembers[5]],
    tags: ['SAML SSO', 'Enterprise', 'Billing', 'Self-Serve', 'RBAC'],
    budget: '$52,000',
    client: 'Customer Success & Enterprise Sales',
    keyObjectives: [
      'Automated tenant provisioning down from 4 hours to 30 seconds',
      'Full self-serve SAML 2.0 configuration for Okta, Azure AD, and Ping',
      'Exportable audit log dashboard with immutable verification'
    ]
  },
  {
    id: 'proj-6',
    slug: 'analytics-pipeline',
    name: 'Real-Time Telemetry & Analytics Pipeline',
    category: 'Data Platform',
    description: 'Building Kafka and ClickHouse ingestion pipeline capable of processing 25,000 events/sec with sub-second dashboard query response for real-time team productivity reports.',
    status: 'in_progress',
    progress: 54,
    startDate: '2026-08-15',
    dueDate: '2026-11-30',
    manager: currentUser, // Alex Morgan
    members: [currentUser, teamMembers[2], teamMembers[4], teamMembers[8]],
    tags: ['Kafka', 'ClickHouse', 'Data Pipeline', 'Real-Time', 'Grafana'],
    budget: '$65,000',
    client: 'Data & Analytics Unit',
    keyObjectives: [
      'Stream team activity telemetry with under 2-second dashboard latency',
      'Support custom SQL ad-hoc queries for workspace enterprise admins',
      'Compress historical analytical storage footprint by 65%'
    ]
  }
];

export const tasks: Task[] = [
  // Website Redesign tasks
  {
    id: 'task-101',
    projectId: 'proj-1',
    projectName: 'Website Redesign',
    title: 'Audit existing marketing page typography & color tokens',
    description: 'Review all legacy CSS styling and identify inconsistent font weights, contrast ratios, and color palettes that violate accessibility WCAG AAA.',
    status: 'done',
    priority: 'medium',
    assignee: teamMembers[3], // Elena Rostova
    dueDate: '2026-08-20',
    estimatedHours: 16,
    completedHours: 14,
    tags: ['Accessibility', 'Design System', 'Typography'],
    createdAt: '2026-08-05'
  },
  {
    id: 'task-102',
    projectId: 'proj-1',
    projectName: 'Website Redesign',
    title: 'Design interactive pricing tier comparison calculator',
    description: 'Create high-fidelity Figma components for dynamic billing toggle (monthly vs yearly) with volume-discount slider and seat selector.',
    status: 'done',
    priority: 'high',
    assignee: teamMembers[3], // Elena
    dueDate: '2026-09-02',
    estimatedHours: 24,
    completedHours: 22,
    tags: ['Figma', 'Pricing', 'UI Component'],
    createdAt: '2026-08-15'
  },
  {
    id: 'task-103',
    projectId: 'proj-1',
    projectName: 'Website Redesign',
    title: 'Implement responsive navigation bar with mega-menu dropdowns',
    description: 'Build accessible desktop and mobile navigation header with resources dropdown, company links, and live auth status badge.',
    status: 'done',
    priority: 'urgent',
    assignee: teamMembers[1], // Sarah Chen
    dueDate: '2026-09-18',
    estimatedHours: 20,
    completedHours: 18,
    tags: ['Frontend', 'Navigation', 'Responsive'],
    createdAt: '2026-09-05'
  },
  {
    id: 'task-104',
    projectId: 'proj-1',
    projectName: 'Website Redesign',
    title: 'Develop Hero Section interactive preview animation',
    description: 'Code the simulated interactive dashboard workspace preview with mock kanban cards and live micro-animations.',
    status: 'in_progress',
    priority: 'high',
    assignee: teamMembers[1], // Sarah Chen
    dueDate: '2026-10-10',
    estimatedHours: 32,
    completedHours: 18,
    tags: ['Hero', 'CSS Animation', 'Frontend'],
    createdAt: '2026-09-20'
  },
  {
    id: 'task-105',
    projectId: 'proj-1',
    projectName: 'Website Redesign',
    title: 'Build Resources Hub, Blog and Guide templates',
    description: 'Implement semantic article layouts with table of contents, author cards, read time estimates, and tag filters.',
    status: 'in_progress',
    priority: 'medium',
    assignee: currentUser, // Alex Morgan
    dueDate: '2026-10-15',
    estimatedHours: 28,
    completedHours: 12,
    tags: ['SEO', 'Content', 'Templates'],
    createdAt: '2026-09-22'
  },
  {
    id: 'task-106',
    projectId: 'proj-1',
    projectName: 'Website Redesign',
    title: 'Conduct cross-browser performance and Core Web Vitals audit',
    description: 'Verify Lighthouse score above 95 across Chrome, Safari, Firefox and Edge on 4G throttling.',
    status: 'todo',
    priority: 'urgent',
    assignee: teamMembers[5], // Rachel Patel
    dueDate: '2026-10-28',
    estimatedHours: 18,
    completedHours: 0,
    tags: ['QA', 'Performance', 'Lighthouse'],
    createdAt: '2026-09-25'
  },
  {
    id: 'task-107',
    projectId: 'proj-1',
    projectName: 'Website Redesign',
    title: 'Setup automated Google Tag Manager and conversion telemetry',
    description: 'Configure event tracking for signup CTA clicks, pricing plan views, and demo video completions.',
    status: 'todo',
    priority: 'medium',
    assignee: teamMembers[7], // Maya Lin
    dueDate: '2026-11-05',
    estimatedHours: 12,
    completedHours: 0,
    tags: ['Analytics', 'Marketing', 'Tracking'],
    createdAt: '2026-09-28'
  },
  {
    id: 'task-108',
    projectId: 'proj-1',
    projectName: 'Website Redesign',
    title: 'Final production release sign-off and domain switch',
    description: 'Coordinate DNS TTL reduction, Cloudflare cache purge, and executive leadership approval sign-off.',
    status: 'todo',
    priority: 'high',
    assignee: currentUser, // Alex Morgan
    dueDate: '2026-11-15',
    estimatedHours: 8,
    completedHours: 0,
    tags: ['DevOps', 'Launch', 'Milestone'],
    createdAt: '2026-09-28'
  },

  // Mobile App tasks
  {
    id: 'task-201',
    projectId: 'proj-2',
    projectName: 'Mobile Application v2.0',
    title: 'Implement biometric FaceID / TouchID authentication flow',
    description: 'Add secure keychain token storage and biometric prompt on application resume from background state.',
    status: 'done',
    priority: 'high',
    assignee: teamMembers[1],
    dueDate: '2026-08-30',
    estimatedHours: 25,
    completedHours: 25,
    tags: ['Security', 'Mobile', 'Auth'],
    createdAt: '2026-08-10'
  },
  {
    id: 'task-202',
    projectId: 'proj-2',
    projectName: 'Mobile Application v2.0',
    title: 'Build offline local SQLite task synchronization engine',
    description: 'Handle merge conflicts and optimistic task status transitions when client is disconnected from internet.',
    status: 'in_progress',
    priority: 'urgent',
    assignee: teamMembers[2],
    dueDate: '2026-10-18',
    estimatedHours: 45,
    completedHours: 28,
    tags: ['Offline-Sync', 'Database', 'Mobile'],
    createdAt: '2026-08-25'
  },
  {
    id: 'task-203',
    projectId: 'proj-2',
    projectName: 'Mobile Application v2.0',
    title: 'Push notification deep-linking for task assignments',
    description: 'Ensure tapping on assignment alerts routes directly to project task modal with highlighted comment field.',
    status: 'in_review',
    priority: 'medium',
    assignee: teamMembers[8],
    dueDate: '2026-10-12',
    estimatedHours: 16,
    completedHours: 15,
    tags: ['Notifications', 'DeepLink'],
    createdAt: '2026-09-10'
  },
  {
    id: 'task-204',
    projectId: 'proj-2',
    projectName: 'Mobile Application v2.0',
    title: 'Conduct iOS TestFlight external beta distribution',
    description: 'Enroll 250 enterprise beta users and monitor crash-free sessions threshold via Sentry.',
    status: 'todo',
    priority: 'high',
    assignee: teamMembers[5],
    dueDate: '2026-11-10',
    estimatedHours: 20,
    completedHours: 0,
    tags: ['Beta', 'iOS', 'Release'],
    createdAt: '2026-09-20'
  },

  // Brand Identity tasks
  {
    id: 'task-301',
    projectId: 'proj-3',
    projectName: 'Brand Identity & Design System',
    title: 'Draft master color palette and semantic tokens (Light & Dark)',
    description: 'Define primary indigo accents, neutral slates, emerald success, amber warning, and rose error color tokens.',
    status: 'done',
    priority: 'high',
    assignee: teamMembers[3],
    dueDate: '2026-07-15',
    estimatedHours: 30,
    completedHours: 30,
    tags: ['Figma', 'Tokens', 'Palette'],
    createdAt: '2026-06-15'
  },
  {
    id: 'task-302',
    projectId: 'proj-3',
    projectName: 'Brand Identity & Design System',
    title: 'Design customized 64-item vector iconography set',
    description: 'Ensure 24x24 pixel grid alignment with consistent 2px stroke width and rounded terminals.',
    status: 'done',
    priority: 'medium',
    assignee: teamMembers[3],
    dueDate: '2026-08-20',
    estimatedHours: 40,
    completedHours: 40,
    tags: ['Icons', 'Vector', 'Illustrations'],
    createdAt: '2026-07-20'
  },
  {
    id: 'task-303',
    projectId: 'proj-3',
    projectName: 'Brand Identity & Design System',
    title: 'Compile Brand Guidelines PDF handbook for corporate partners',
    description: 'Include logo clear space, improper usage examples, email signature banners, and print merchandise specs.',
    status: 'in_review',
    priority: 'high',
    assignee: currentUser,
    dueDate: '2026-10-14',
    estimatedHours: 22,
    completedHours: 20,
    tags: ['Brand Guidelines', 'PDF', 'Legal'],
    createdAt: '2026-09-01'
  },

  // Cloud migration tasks
  {
    id: 'task-401',
    projectId: 'proj-4',
    projectName: 'Q3 Multi-Cloud Infrastructure Migration',
    title: 'Provision production Kubernetes EKS clusters in eu-central-1',
    description: 'Set up Terraform scripts for VPC peering, private subnets, NAT gateways, and IAM role bindings.',
    status: 'in_progress',
    priority: 'urgent',
    assignee: teamMembers[4],
    dueDate: '2026-10-25',
    estimatedHours: 36,
    completedHours: 14,
    tags: ['DevOps', 'Kubernetes', 'AWS'],
    createdAt: '2026-09-05'
  },
  {
    id: 'task-402',
    projectId: 'proj-4',
    projectName: 'Q3 Multi-Cloud Infrastructure Migration',
    title: 'Conduct PostgreSQL multi-region replication latency benchmark',
    description: 'Verify streaming replication lag remains under 120ms during peak load tests.',
    status: 'todo',
    priority: 'high',
    assignee: teamMembers[2],
    dueDate: '2026-11-05',
    estimatedHours: 20,
    completedHours: 0,
    tags: ['PostgreSQL', 'Performance', 'DBA'],
    createdAt: '2026-09-12'
  },
  {
    id: 'task-403',
    projectId: 'proj-4',
    projectName: 'Q3 Multi-Cloud Infrastructure Migration',
    title: 'Perform SOC2 cloud vulnerability penetration drill',
    description: 'Execute automated blackbox and whitebox compliance scans on newly configured VPC endpoints.',
    status: 'todo',
    priority: 'high',
    assignee: teamMembers[9],
    dueDate: '2026-11-20',
    estimatedHours: 28,
    completedHours: 0,
    tags: ['Security', 'SOC2', 'PenTest'],
    createdAt: '2026-09-18'
  },

  // Customer Portal tasks
  {
    id: 'task-501',
    projectId: 'proj-5',
    projectName: 'Customer Self-Service Portal Revamp',
    title: 'Implement SAML 2.0 Identity Provider automated validation',
    description: 'Provide live XML metadata parser and certificate test sandbox for enterprise IT administrators.',
    status: 'done',
    priority: 'urgent',
    assignee: teamMembers[2],
    dueDate: '2026-06-30',
    estimatedHours: 40,
    completedHours: 40,
    tags: ['SSO', 'SAML', 'Auth'],
    createdAt: '2026-05-01'
  },
  {
    id: 'task-502',
    projectId: 'proj-5',
    projectName: 'Customer Self-Service Portal Revamp',
    title: 'Build self-serve invoice download and PDF receipt generator',
    description: 'Allow workspace owners to download historical VAT-compliant tax invoices with single click.',
    status: 'done',
    priority: 'medium',
    assignee: teamMembers[8],
    dueDate: '2026-07-25',
    estimatedHours: 18,
    completedHours: 18,
    tags: ['Billing', 'Invoices', 'Stripe'],
    createdAt: '2026-06-10'
  },

  // Analytics Pipeline tasks
  {
    id: 'task-601',
    projectId: 'proj-6',
    projectName: 'Real-Time Telemetry & Analytics Pipeline',
    title: 'Deploy Kafka message broker cluster on AWS MSK',
    description: 'Configure 3 broker nodes across distinct availability zones with automatic partition rebalancing.',
    status: 'done',
    priority: 'high',
    assignee: teamMembers[4],
    dueDate: '2026-09-15',
    estimatedHours: 30,
    completedHours: 30,
    tags: ['Kafka', 'Streaming', 'DevOps'],
    createdAt: '2026-08-20'
  },
  {
    id: 'task-602',
    projectId: 'proj-6',
    projectName: 'Real-Time Telemetry & Analytics Pipeline',
    title: 'Build real-time team velocity calculation aggregator',
    description: 'Calculate rolling 14-day sprint velocity and story points completion rates in ClickHouse.',
    status: 'in_progress',
    priority: 'urgent',
    assignee: currentUser,
    dueDate: '2026-10-16',
    estimatedHours: 25,
    completedHours: 14,
    tags: ['ClickHouse', 'SQL', 'Productivity'],
    createdAt: '2026-09-08'
  },
  {
    id: 'task-603',
    projectId: 'proj-6',
    projectName: 'Real-Time Telemetry & Analytics Pipeline',
    title: 'Design executive productivity reporting dashboards',
    description: 'Wireframe interactive charts for task cycle time, PR merge velocity, and blocker duration.',
    status: 'in_review',
    priority: 'medium',
    assignee: teamMembers[3],
    dueDate: '2026-10-10',
    estimatedHours: 20,
    completedHours: 18,
    tags: ['Dashboard', 'Reports', 'Figma'],
    createdAt: '2026-09-15'
  }
];

export const projectFiles: ProjectFile[] = [
  // Website Redesign files
  {
    id: 'file-1',
    projectId: 'proj-1',
    name: 'WorkFlowHub-Design-System-v2.4.fig',
    size: '84.2 MB',
    type: 'figma',
    uploadedBy: teamMembers[3], // Elena Rostova
    uploadedAt: '2026-09-24 14:32',
    downloadUrl: '#'
  },
  {
    id: 'file-2',
    projectId: 'proj-1',
    name: 'Product_Requirements_Document_Redesign_2026.pdf',
    size: '4.8 MB',
    type: 'pdf',
    uploadedBy: currentUser, // Alex Morgan
    uploadedAt: '2026-08-04 10:15',
    downloadUrl: '#'
  },
  {
    id: 'file-3',
    projectId: 'proj-1',
    name: 'Website_SEO_Keyword_Strategy_Audit.sheet',
    size: '1.2 MB',
    type: 'sheet',
    uploadedBy: teamMembers[7], // Maya Lin
    uploadedAt: '2026-09-12 16:45',
    downloadUrl: '#'
  },
  {
    id: 'file-4',
    projectId: 'proj-1',
    name: 'Interactive_Hero_Animation_Mockup.archive',
    size: '32.1 MB',
    type: 'archive',
    uploadedBy: teamMembers[1], // Sarah Chen
    uploadedAt: '2026-09-28 09:20',
    downloadUrl: '#'
  },
  {
    id: 'file-5',
    projectId: 'proj-1',
    name: 'Customer_Conversion_Funnels_Report.pdf',
    size: '3.4 MB',
    type: 'pdf',
    uploadedBy: currentUser, // Alex Morgan
    uploadedAt: '2026-09-15 11:00',
    downloadUrl: '#'
  },

  // Mobile App files
  {
    id: 'file-6',
    projectId: 'proj-2',
    name: 'Mobile_Wireframes_iOS_Android_Final.fig',
    size: '62.0 MB',
    type: 'figma',
    uploadedBy: teamMembers[3],
    uploadedAt: '2026-08-18 15:40',
    downloadUrl: '#'
  },
  {
    id: 'file-7',
    projectId: 'proj-2',
    name: 'Offline_Sync_Architecture_Whitepaper.pdf',
    size: '2.9 MB',
    type: 'pdf',
    uploadedBy: teamMembers[2],
    uploadedAt: '2026-09-02 13:22',
    downloadUrl: '#'
  }
];

export const projectActivities: ProjectActivity[] = [
  {
    id: 'act-1',
    projectId: 'proj-1',
    user: teamMembers[1],
    action: 'merged pull request #48',
    target: 'feature/nav-bar-redesign into main',
    timestamp: '2 hours ago'
  },
  {
    id: 'act-2',
    projectId: 'proj-1',
    user: currentUser,
    action: 'updated sprint status of',
    target: 'Build Resources Hub templates to In Progress',
    timestamp: '4 hours ago'
  },
  {
    id: 'act-3',
    projectId: 'proj-1',
    user: teamMembers[3],
    action: 'uploaded file',
    target: 'WorkFlowHub-Design-System-v2.4.fig',
    timestamp: 'Yesterday at 3:15 PM'
  },
  {
    id: 'act-4',
    projectId: 'proj-1',
    user: teamMembers[5],
    action: 'added comments on task',
    target: 'Conduct cross-browser performance audit',
    timestamp: '2 days ago'
  },
  {
    id: 'act-5',
    projectId: 'proj-1',
    user: currentUser,
    action: 'rescheduled project milestone',
    target: 'Website Redesign Launch to Nov 15, 2026',
    timestamp: '3 days ago'
  }
];

export const channels: Channel[] = [
  { id: 'chan-1', name: 'general', description: 'Company-wide announcements and updates', isPrivate: false, memberCount: 42 },
  { id: 'chan-2', name: 'proj-website-redesign', description: 'Coordination channel for Website Redesign initiative', isPrivate: false, memberCount: 6 },
  { id: 'chan-3', name: 'proj-mobile-v2', description: 'Technical discussions for mobile app architecture', isPrivate: false, memberCount: 5 },
  { id: 'chan-4', name: 'design-critique', description: 'Weekly UI/UX reviews, figma feedback, and design tokens', isPrivate: false, memberCount: 8 },
  { id: 'chan-5', name: 'devops-alerts', description: 'CI/CD pipeline builds, deployment status, and alerts', isPrivate: true, memberCount: 4 }
];

export const messages: Message[] = [
  {
    id: 'msg-1',
    sender: teamMembers[1], // Sarah Chen
    content: 'Good morning everyone! Just deployed the preview build of the new mega-menu navigation. Would love quick feedback on the mobile drawer transition.',
    timestamp: 'Today at 09:15 AM',
    channelId: 'chan-2'
  },
  {
    id: 'msg-2',
    sender: teamMembers[3], // Elena Rostova
    content: 'Checked the drawer on iPhone 15 Pro — the spring physics look buttery smooth! Let us make sure the contrast on the dark mode toggle meets WCAG standards.',
    timestamp: 'Today at 09:32 AM',
    channelId: 'chan-2'
  },
  {
    id: 'msg-3',
    sender: currentUser, // Alex Morgan
    content: 'Great progress team! I updated the project schedule. Our target for full staging rollout is next Friday. Rachel, when can we schedule the performance run?',
    timestamp: 'Today at 10:04 AM',
    channelId: 'chan-2'
  },
  {
    id: 'msg-4',
    sender: teamMembers[5], // Rachel Patel
    content: 'I have scheduled automated Lighthouse and Playwright runs for Thursday morning at 8am PST. Will post the consolidated PDF report here.',
    timestamp: 'Today at 10:18 AM',
    channelId: 'chan-2'
  }
];

export const notifications: NotificationItem[] = [
  {
    id: 'notif-1',
    title: 'Task Assigned',
    message: 'Elena Rostova assigned you to "Compile Brand Guidelines PDF handbook".',
    timestamp: '15 minutes ago',
    read: false,
    type: 'task',
    link: '/app/projects/brand-identity-refresh/tasks'
  },
  {
    id: 'notif-2',
    title: 'Project Milestone Update',
    message: 'Website Redesign achieved 68% completion milestone.',
    timestamp: '2 hours ago',
    read: false,
    type: 'project',
    link: '/app/projects/website-redesign'
  },
  {
    id: 'notif-3',
    title: 'New Comment on Task',
    message: 'Rachel Patel commented on "Conduct cross-browser performance audit".',
    timestamp: '5 hours ago',
    read: true,
    type: 'task',
    link: '/app/projects/website-redesign/tasks'
  },
  {
    id: 'notif-4',
    title: 'Billing Receipt Available',
    message: 'Your monthly Pro Enterprise invoice for $240.00 is ready for download.',
    timestamp: '1 day ago',
    read: true,
    type: 'billing',
    link: '/app/billing'
  },
  {
    id: 'notif-5',
    title: 'Security Alert: New Sign-in',
    message: 'New sign-in detected from Chrome on macOS in San Francisco, CA.',
    timestamp: '3 days ago',
    read: true,
    type: 'security',
    link: '/app/settings/security'
  }
];

export const invoices: Invoice[] = [
  { id: 'INV-2026-009', date: 'Sept 01, 2026', amount: '$240.00', status: 'paid', plan: 'Enterprise Business Tier (12 seats)', pdfUrl: '#' },
  { id: 'INV-2026-008', date: 'Aug 01, 2026', amount: '$240.00', status: 'paid', plan: 'Enterprise Business Tier (12 seats)', pdfUrl: '#' },
  { id: 'INV-2026-007', date: 'Jul 01, 2026', amount: '$240.00', status: 'paid', plan: 'Enterprise Business Tier (12 seats)', pdfUrl: '#' },
  { id: 'INV-2026-006', date: 'Jun 01, 2026', amount: '$200.00', status: 'paid', plan: 'Pro Business Tier (10 seats)', pdfUrl: '#' },
  { id: 'INV-2026-005', date: 'May 01, 2026', amount: '$200.00', status: 'paid', plan: 'Pro Business Tier (10 seats)', pdfUrl: '#' }
];

export const blogPosts: BlogPost[] = [
  {
    id: 'blog-1',
    slug: 'scaling-async-engineering-teams',
    title: 'How High-Velocity Engineering Teams Scale Asynchronous Project Workflows',
    excerpt: 'Why eliminating recurring status meetings and adopting structured project dashboards increases code throughput by 40%.',
    category: 'Engineering',
    author: currentUser,
    publishedAt: 'September 22, 2026',
    readTime: '6 min read',
    tags: ['Remote Work', 'Productivity', 'Engineering Leadership'],
    content: `Modern engineering organizations waste thousands of collective hours every quarter sitting in passive status meetings. In this deep-dive, we share how teams at WorkFlowHub transitioned to asynchronous pull request workflows, centralized project roadmaps, and documented sprint goals.`
  },
  {
    id: 'blog-2',
    slug: 'mastering-design-tokens-multiplatform',
    title: 'Mastering Design Tokens: Seamless Sync Between Figma, Web, and Mobile',
    excerpt: 'A comprehensive guide to managing design tokens across platforms without manual translation or styling drift.',
    category: 'Product',
    author: teamMembers[3], // Elena Rostova
    publishedAt: 'September 14, 2026',
    readTime: '8 min read',
    tags: ['Design Systems', 'Figma', 'Frontend Architecture'],
    content: `Design systems often fracture when web and mobile teams operate in silos. By treating design tokens as immutable JSON packages distributed via automated npm artifacts, we achieved zero discrepancy across iOS, Android, and Web clients.`
  },
  {
    id: 'blog-3',
    slug: 'agile-sprint-velocity-metrics-guide',
    title: 'The Truth About Sprint Velocity: Metrics That Actually Predict Delivery',
    excerpt: 'Stop gaming story points. Here are the 4 health metrics that accurately predict on-time software releases.',
    category: 'Agile',
    author: teamMembers[6], // Liam Johnson
    publishedAt: 'September 05, 2026',
    readTime: '7 min read',
    tags: ['Scrum', 'Sprint Planning', 'Metrics'],
    content: `Traditional velocity charts are frequently distorted by scope creep and arbitrary sizing. We break down lead time distribution, cycle time percentiles, pull request time-to-merge, and work-in-progress (WIP) caps.`
  },
  {
    id: 'blog-4',
    slug: 'zero-downtime-cloud-migration-playbook',
    title: 'Zero-Downtime Multi-Cloud Migration Playbook: Lessons from 10M Requests/Day',
    excerpt: 'How our infrastructure team migrated multi-terabyte production databases with zero customer disruption.',
    category: 'Engineering',
    author: teamMembers[4], // David Kim
    publishedAt: 'August 28, 2026',
    readTime: '11 min read',
    tags: ['DevOps', 'Cloud', 'PostgreSQL', 'Kubernetes'],
    content: `Migrating live customer traffic requires meticulous orchestration. Explore our dual-write architecture, automated canary routing with Envoy proxies, and instant DNS failover recipes.`
  }
];

export const guideArticles: GuideArticle[] = [
  {
    id: 'guide-1',
    slug: 'getting-started-with-workflowhub',
    title: 'WorkFlowHub Quickstart: From Signup to First Sprint in 10 Minutes',
    description: 'Learn how to set up your team workspace, invite collaborators, create your first project, and configure automated task boards.',
    difficulty: 'Beginner',
    duration: '10 min read',
    sections: [
      {
        title: '1. Setting up your Workspace & Organization',
        content: 'Navigate to Workspace Settings to choose your company URL, configure default timezone, and upload brand logos for white-labeled client portals.'
      },
      {
        title: '2. Creating Projects and Sprints',
        content: 'Create projects under /app/projects. Assign a designated Project Manager, set target budget and due dates, and configure Kanban stages.'
      },
      {
        title: '3. Inviting Members & Role-Based Permissions',
        content: 'Head to the Team Directory to invite coworkers via email. Assign roles such as Admin, Member, or Guest with granular project access controls.'
      },
      {
        title: '4. Tracking Tasks and Submitting Reviews',
        content: 'Tasks support markdown descriptions, sub-checklists, priority tags (Urgent, High, Medium, Low), and direct file attachments up to 100MB.'
      }
    ]
  },
  {
    id: 'guide-2',
    slug: 'agile-sprint-planning-masterclass',
    title: 'Agile Sprint Planning & Backlog Grooming with WorkFlowHub',
    description: 'Structure two-week sprints, run asynchronous standups, estimate story points, and monitor real-time burndown charts.',
    difficulty: 'Intermediate',
    duration: '15 min read',
    sections: [
      {
        title: '1. Backlog Grooming and Priority Matrix',
        content: 'Organize backlog items into Epics. Filter tasks by priority and tag backlog issues ready for sprint refinement.'
      },
      {
        title: '2. Setting Capacity and WIP Limits',
        content: 'Prevent developer burnout by establishing hard WIP (Work in Progress) limits per column on your Kanban board.'
      },
      {
        title: '3. Monitoring Burndown and Productivity Reports',
        content: 'Visit the Productivity Report page under /app/reports/productivity to inspect daily burn-rate, completed hours, and blocked task alerts.'
      }
    ]
  },
  {
    id: 'guide-3',
    slug: 'managing-project-files-and-assets',
    title: 'Centralized Asset Management: Storing and Versioning Project Files',
    description: 'Learn how to attach design mockups, specification documents, and spreadsheets directly to project workspaces.',
    difficulty: 'Beginner',
    duration: '8 min read',
    sections: [
      {
        title: '1. Navigating Project Files',
        content: 'Each project contains a dedicated Files repository accessible at /app/projects/:projectId/files. All project assets are indexed and searchable.'
      },
      {
        title: '2. File Previews and Version History',
        content: 'Preview Figma designs, PDF documents, and spreadsheets natively inside the browser without downloading third-party software.'
      }
    ]
  },
  {
    id: 'guide-4',
    slug: 'enterprise-security-and-compliance',
    title: 'Enterprise Security, 2FA, and Audit Log Compliance',
    description: 'Configure mandatory Two-Factor Authentication, manage active employee sessions, and download compliance audit trails.',
    difficulty: 'Advanced',
    duration: '12 min read',
    sections: [
      {
        title: '1. Two-Factor Authentication (2FA) Setup',
        content: 'Users can enforce TOTP authenticator app verification from /app/settings/security to protect against compromised credentials.'
      },
      {
        title: '2. Managing Active Login Sessions',
        content: 'Inspect current logged-in browser sessions, geographic IP locations, and terminate unauthorized active sessions instantly.'
      }
    ]
  }
];

export const helpCategories: HelpCategory[] = [
  {
    id: 'cat-projects',
    name: 'Projects & Tasks Management',
    description: 'Everything you need to know about creating, editing, and archiving projects and sprint boards.',
    articles: [
      { id: 'art-1', title: 'Where can I see all my projects?', summary: 'All active and completed projects are listed on the main Projects dashboard at /app/projects with status filters and search.', anchor: 'projects-list' },
      { id: 'art-2', title: 'How do I view tasks for a specific project?', summary: 'Navigate to any project overview and click the Tasks tab, or directly access /app/projects/:projectId/tasks.', anchor: 'project-tasks' },
      { id: 'art-3', title: 'Where can I find the project manager?', summary: 'The project manager is highlighted at the top of every project overview page and under the project team tab.', anchor: 'project-manager' },
      { id: 'art-4', title: 'Where are project files and attachments stored?', summary: 'Each project has a dedicated files tab at /app/projects/:projectId/files where team members can upload, search, and download assets.', anchor: 'project-files' }
    ]
  },
  {
    id: 'cat-account',
    name: 'Account & Profile Settings',
    description: 'Managing your personal profile, credentials, password reset, and organization preferences.',
    articles: [
      { id: 'art-5', title: 'How do I update my profile information?', summary: 'Edit your full name, avatar, job title, bio, and contact phone number at /app/settings/profile.', anchor: 'update-profile' },
      { id: 'art-6', title: 'Where can I change my password?', summary: 'Password change and credential updates are located under the Security settings page at /app/settings/security.', anchor: 'change-password' },
      { id: 'art-7', title: 'How do I update my notification preferences?', summary: 'Customize email digests, desktop alerts, and event triggers at /app/settings/notifications.', anchor: 'notifications' }
    ]
  },
  {
    id: 'cat-reports',
    name: 'Reports & Analytics',
    description: 'Analyzing team velocity, task completion timelines, budget utilization, and productivity insights.',
    articles: [
      { id: 'art-8', title: 'Where can I find the productivity report?', summary: 'Executive team productivity metrics, completed hours, and member throughput can be found at /app/reports/productivity.', anchor: 'productivity-report' },
      { id: 'art-9', title: 'Where can I check project health and delivery status?', summary: 'Comprehensive project health indicators, budgets, and milestone delivery rates are at /app/reports/project.', anchor: 'project-health' }
    ]
  },
  {
    id: 'cat-billing',
    name: 'Billing & Subscriptions',
    description: 'Managing company invoices, updating credit cards, seat expansion, and plan upgrades.',
    articles: [
      { id: 'art-10', title: 'Where can I check my billing information and invoices?', summary: 'Subscription tier, payment method, renewal date, and downloadable invoice receipts are located at /app/billing.', anchor: 'billing-info' }
    ]
  }
];
