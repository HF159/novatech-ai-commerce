import React, { useState, useEffect } from 'react';
import { useAppSelector } from '../../store';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  message_type: string;
}

interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
  last_message: {
    content: string;
    role: string;
    timestamp: string;
  } | null;
  status: string;
}

interface ConversationDetails {
  conversation_id: string;
  title: string;
  created_at: string;
  updated_at: string;
  status: string;
  messages: Message[];
  message_count: number;
}

const ChatHistory: React.FC = () => {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConversation, setSelectedConversation] = useState<ConversationDetails | null>(null);
  const [newMessage, setNewMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Get actual auth token from Redux store
  const { token } = useAppSelector((state) => state.auth);
  
  const getAuthToken = () => {
    return token || localStorage.getItem('auth_token') || '';
  };

  // API base URL - adjust based on your setup
  const API_BASE_URL = 'http://localhost:8001'; // or wherever your FastAPI server is running

  // Fetch conversations list
  const fetchConversations = async () => {
    const authToken = getAuthToken();
    if (!authToken) {
      setError('Authentication required. Please log in.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`${API_BASE_URL}/api/v1/chat/conversations?limit=20&offset=0`, {
        headers: {
          'Authorization': `Bearer ${authToken}`,
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setConversations(data.conversations || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch conversations');
    } finally {
      setLoading(false);
    }
  };

  // Fetch conversation details
  const fetchConversationDetails = async (conversationId: string) => {
    const authToken = getAuthToken();
    if (!authToken) {
      setError('Authentication required. Please log in.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`${API_BASE_URL}/api/v1/chat/conversations/${conversationId}`, {
        headers: {
          'Authorization': `Bearer ${authToken}`,
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setSelectedConversation(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch conversation details');
    } finally {
      setLoading(false);
    }
  };

  // Continue conversation with new message
  const continueConversation = async (conversationId: string, message: string) => {
    const authToken = getAuthToken();
    if (!authToken) {
      setError('Authentication required. Please log in.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`${API_BASE_URL}/api/v1/chat/conversations/${conversationId}/continue`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${authToken}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ content: message }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      // Refresh conversation details to show new messages
      await fetchConversationDetails(conversationId);
      setNewMessage('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message');
    } finally {
      setLoading(false);
    }
  };

  // Start new conversation
  const startNewConversation = async () => {
    const authToken = getAuthToken();
    if (!authToken) {
      setError('Authentication required. Please log in.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`${API_BASE_URL}/api/v1/chat/conversation/start`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${authToken}`,
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      // Refresh conversations list
      await fetchConversations();
      
      // Open the new conversation
      await fetchConversationDetails(data.conversation_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start new conversation');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchConversations();
  }, []);

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString() + ' ' + new Date(dateString).toLocaleTimeString();
  };

  return (
    <div className="flex h-screen bg-gray-100">
      {/* Sidebar - Conversations List */}
      <div className="w-1/3 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold text-gray-800">Chat History</h2>
            <button
              onClick={startNewConversation}
              disabled={loading}
              className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium disabled:opacity-50"
            >
              New Chat
            </button>
          </div>
          
          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}
        </div>

        <div className="flex-1 overflow-y-auto">
          {loading && conversations.length === 0 ? (
            <div className="p-4 text-center text-gray-500">Loading conversations...</div>
          ) : conversations.length === 0 ? (
            <div className="p-4 text-center text-gray-500">No conversations yet. Start a new chat!</div>
          ) : (
            conversations.map((conversation) => (
              <div
                key={conversation.id}
                onClick={() => fetchConversationDetails(conversation.id)}
                className={`p-4 border-b border-gray-100 cursor-pointer hover:bg-gray-50 ${
                  selectedConversation?.conversation_id === conversation.id ? 'bg-blue-50 border-blue-200' : ''
                }`}
              >
                <div className="flex justify-between items-start mb-2">
                  <h3 className="font-medium text-gray-800 truncate">{conversation.title}</h3>
                  <span className="text-xs text-gray-500 ml-2">
                    {conversation.message_count} msgs
                  </span>
                </div>
                
                {conversation.last_message && (
                  <p className="text-sm text-gray-600 truncate mb-1">
                    {conversation.last_message.role === 'user' ? 'You: ' : 'AI: '}
                    {conversation.last_message.content}
                  </p>
                )}
                
                <div className="flex justify-between items-center text-xs text-gray-500">
                  <span>{formatDate(conversation.updated_at)}</span>
                  <span className={`px-2 py-1 rounded-full ${
                    conversation.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                  }`}>
                    {conversation.status}
                  </span>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {selectedConversation ? (
          <>
            {/* Chat Header */}
            <div className="p-4 border-b border-gray-200 bg-white">
              <h2 className="text-lg font-semibold text-gray-800">{selectedConversation.title}</h2>
              <p className="text-sm text-gray-600">
                Created: {formatDate(selectedConversation.created_at)} | 
                Last updated: {formatDate(selectedConversation.updated_at)}
              </p>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {selectedConversation.messages.map((message, index) => (
                <div
                  key={index}
                  className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                      message.role === 'user'
                        ? 'bg-blue-500 text-white'
                        : 'bg-gray-200 text-gray-800'
                    }`}
                  >
                    <p className="text-sm">{message.content}</p>
                    <p className="text-xs mt-1 opacity-75">
                      {formatDate(message.timestamp)}
                    </p>
                  </div>
                </div>
              ))}
            </div>

            {/* Message Input */}
            <div className="p-4 border-t border-gray-200 bg-white">
              <div className="flex space-x-2">
                <input
                  type="text"
                  value={newMessage}
                  onChange={(e) => setNewMessage(e.target.value)}
                  onKeyPress={(e) => {
                    if (e.key === 'Enter' && !loading && newMessage.trim()) {
                      continueConversation(selectedConversation.conversation_id, newMessage.trim());
                    }
                  }}
                  placeholder="Type your message..."
                  className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  disabled={loading}
                />
                <button
                  onClick={() => {
                    if (newMessage.trim()) {
                      continueConversation(selectedConversation.conversation_id, newMessage.trim());
                    }
                  }}
                  disabled={loading || !newMessage.trim()}
                  className="bg-blue-500 hover:bg-blue-600 text-white px-6 py-2 rounded-lg font-medium disabled:opacity-50"
                >
                  {loading ? 'Sending...' : 'Send'}
                </button>
              </div>
            </div>
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center bg-gray-50">
            <div className="text-center">
              <div className="text-gray-400 mb-4">
                <svg className="w-16 h-16 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
              </div>
              <h3 className="text-lg font-medium text-gray-800 mb-2">Select a conversation</h3>
              <p className="text-gray-600">Choose a conversation from the sidebar to view and continue chatting</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatHistory;