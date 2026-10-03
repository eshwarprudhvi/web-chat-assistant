import React, { useState } from 'react';
import { channels, messages as initialMessages, teamMembers, currentUser } from '../../data/mockData';
import { Message, Channel } from '../../types';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import {
  MessageSquare,
  Hash,
  Lock,
  Send,
  Paperclip,
  Smile,
  Users
} from 'lucide-react';

export const MessagesPage: React.FC = () => {
  const [activeChannel, setActiveChannel] = useState<Channel>(channels[1]); // Default to #proj-website-redesign
  const [messageList, setMessageList] = useState<Message[]>(initialMessages);
  const [inputText, setInputText] = useState('');

  const currentMessages = messageList.filter(m => !m.channelId || m.channelId === activeChannel.id);

  const handleSendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim()) return;

    const newMsg: Message = {
      id: `msg-${Date.now()}`,
      sender: currentUser,
      content: inputText,
      timestamp: 'Just now',
      channelId: activeChannel.id
    };

    setMessageList([...messageList, newMsg]);
    setInputText('');
  };

  return (
    <div id="messages-page-root">
      <div className="page-header" style={{ marginBottom: '1.25rem' }}>
        <div>
          <Breadcrumbs items={[{ label: 'Team Messages' }]} />
          <h1 className="page-title">Team Channels & Conversations</h1>
        </div>
      </div>

      <div className="messages-layout" id="team-messages">
        {/* Left Sidebar: Channels & DMs */}
        <aside className="messages-sidebar" id="channels-list">
          <div style={{ padding: '1rem', borderBottom: '1px solid var(--border-subtle)' }}>
            <h2 style={{ fontSize: '0.875rem', fontWeight: 700, color: 'var(--text-secondary)' }}>
              CHANNELS ({channels.length})
            </h2>
          </div>

          <div style={{ padding: '0.5rem', flex: 1, overflowY: 'auto' }}>
            {channels.map((chan) => (
              <button
                key={chan.id}
                onClick={() => setActiveChannel(chan)}
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  padding: '0.55rem 0.75rem',
                  borderRadius: 'var(--radius-md)',
                  background: activeChannel.id === chan.id ? 'var(--primary-light)' : 'transparent',
                  color: activeChannel.id === chan.id ? 'var(--primary)' : 'var(--text-secondary)',
                  fontWeight: activeChannel.id === chan.id ? 700 : 500,
                  fontSize: '0.875rem',
                  border: 'none',
                  cursor: 'pointer',
                  textAlign: 'left',
                  marginBottom: '0.2rem'
                }}
              >
                {chan.isPrivate ? <Lock size={15} /> : <Hash size={15} />}
                <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', flex: 1 }}>
                  {chan.name}
                </span>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-light)' }}>{chan.memberCount}</span>
              </button>
            ))}

            <div style={{ padding: '0.75rem 0.5rem 0.25rem', marginTop: '1rem', fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-light)', textTransform: 'uppercase' }}>
              Direct Contacts
            </div>
            {teamMembers.slice(1, 6).map((m) => (
              <div
                key={m.id}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  padding: '0.45rem 0.75rem',
                  fontSize: '0.8125rem',
                  color: 'var(--text-secondary)'
                }}
              >
                <img src={m.avatar} alt={m.name} className="avatar avatar-sm" />
                <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{m.name}</span>
              </div>
            ))}
          </div>
        </aside>

        {/* Right Main Chat Area */}
        <section className="messages-chat-area">
          {/* Header */}
          <div style={{ padding: '1rem 1.5rem', borderBottom: '1px solid var(--border-subtle)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Hash size={20} style={{ color: 'var(--primary)' }} />
              <div>
                <h3 style={{ fontSize: '1.05rem', fontWeight: 700 }}>{activeChannel.name}</h3>
                <span style={{ fontSize: '0.78125rem', color: 'var(--text-muted)' }}>{activeChannel.description}</span>
              </div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
              <Users size={15} /> {activeChannel.memberCount} members
            </div>
          </div>

          {/* Messages Flow */}
          <div className="messages-flow">
            {currentMessages.map((msg) => (
              <div key={msg.id} className="message-bubble" id={`msg-${msg.id}`}>
                <img src={msg.sender.avatar} alt={msg.sender.name} className="avatar avatar-md" />
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.5rem', marginBottom: '0.2rem' }}>
                    <span style={{ fontWeight: 700, fontSize: '0.875rem' }}>{msg.sender.name}</span>
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-light)' }}>{msg.timestamp}</span>
                  </div>
                  <div style={{ fontSize: '0.9rem', color: 'var(--text-primary)', lineHeight: 1.5 }}>
                    {msg.content}
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Message Input Box */}
          <form onSubmit={handleSendMessage} style={{ padding: '1rem 1.5rem', borderTop: '1px solid var(--border-subtle)', display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
            <input
              type="text"
              className="form-input"
              style={{ flex: 1 }}
              placeholder={`Message #${activeChannel.name}...`}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
            />
            <button type="submit" className="btn btn-primary btn-icon" title="Send Message">
              <Send size={18} />
            </button>
          </form>
        </section>
      </div>
    </div>
  );
};
