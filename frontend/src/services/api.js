const API_BASE_URL = 'http://127.0.0.1:8000/api';

/**
 * Sends a message to the backend and returns the bot's replies as a list.
 * @param {string} message - The user's message
 * @param {string} sessionId - Unique session ID for the conversation
 * @returns {Promise<string[]>} - The bot's list of reply bubbles
 */
export const sendMessage = async (message, sessionId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message,
        session_id: sessionId,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Failed to connect to Benny.');
    }

    const data = await response.json();
    return data.replies; // Return the list of strings
  } catch (error) {
    console.error('API Error:', error);
    throw new Error('Maaf Kak, Benny sedang istirahat sejenak ☕. Coba lagi nanti ya!');
  }
};

