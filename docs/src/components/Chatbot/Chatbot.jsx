import React, { useState, useEffect, useRef } from 'react';
import './Chatbot.css';

const Chatbot = () => {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [selectedText, setSelectedText] = useState('');
  const [useSelectedText, setUseSelectedText] = useState(false);
  const messagesEndRef = useRef(null);

  // Initialize session on component mount
  useEffect(() => {
    createNewSession();
  }, []);

  // Scroll to bottom of messages
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const createNewSession = async () => {
    try {
      const response = await fetch('/api/chat/session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: 'user-123', // In a real app, this would come from auth
          session_config: {
            use_selected_text_only: false,
            model_params: {
              temperature: 0.7,
              max_tokens: 500
            }
          }
        })
      });

      const data = await response.json();
      setSessionId(data.session_id);
    } catch (error) {
      console.error('Error creating session:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || !sessionId || isLoading) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputValue,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: inputValue,
          session_id: sessionId,
          use_selected_text: useSelectedText && selectedText,
          selected_text: useSelectedText ? selectedText : '',
          context_window: 5
        })
      });

      const data = await response.json();
      
      const botMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: data.response,
        sources: data.sources || [],
        timestamp: data.timestamp
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  // Function to get selected text from the page
  useEffect(() => {
    const handleSelection = () => {
      const selectedText = window.getSelection().toString().trim();
      if (selectedText) {
        setSelectedText(selectedText);
        setUseSelectedText(true);
      }
    };

    document.addEventListener('mouseup', handleSelection);
    return () => {
      document.removeEventListener('mouseup', handleSelection);
    };
  }, []);

  return (
    <div className="chatbot-container">
      <div className="chatbot-header">
        <h3>Physical AI Assistant</h3>
        <div className="text-selection-indicator">
          {useSelectedText && selectedText && (
            <span className="selected-text-preview" title={selectedText}>
              Using selected text: {selectedText.substring(0, 30)}...
            </span>
          )}
        </div>
      </div>
      
      <div className="chatbot-messages">
        {messages.length === 0 ? (
          <div className="welcome-message">
            <p>Hello! I'm your Physical AI and Humanoid Robots assistant.</p>
            <p>You can ask me questions about the book content.</p>
            {selectedText && (
              <p>Selected text will be used as context for your questions.</p>
            )}
          </div>
        ) : (
          messages.map((message) => (
            <div 
              key={message.id} 
              className={`message ${message.role === 'user' ? 'user-message' : 'bot-message'}`}
            >
              <div className="message-content">
                <strong>{message.role === 'user' ? 'You:' : 'Assistant:'}</strong>
                <p>{message.content}</p>
                {message.sources && message.sources.length > 0 && (
                  <div className="sources">
                    <small>Sources:</small>
                    <ul>
                      {message.sources.map((source, idx) => (
                        <li key={idx}>{source.title} - {source.section}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
        {isLoading && (
          <div className="message bot-message">
            <div className="message-content">
              <strong>Assistant:</strong>
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      
      <form onSubmit={handleSubmit} className="chatbot-input-form">
        <div className="input-controls">
          <label>
            <input
              type="checkbox"
              checked={useSelectedText}
              onChange={(e) => setUseSelectedText(e.target.checked)}
              disabled={!selectedText}
            />
            Use selected text as context
          </label>
        </div>
        <div className="input-group">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ask about Physical AI, ROS 2, simulation, etc..."
            disabled={isLoading}
          />
          <button type="submit" disabled={isLoading || !sessionId}>
            {isLoading ? 'Sending...' : 'Send'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default Chatbot;