function Header({ clearChat, logout }) {

  return (
    <div className="chat-header">

      <span>Aquaculture AI Assistant</span>

      <div>

        <button
          className="clear-btn"
          onClick={clearChat}
        >
          Clear Chat
        </button>

        <button
          className="logout-btn"
          onClick={logout}
        >
          Logout
        </button>

      </div>

    </div>
  );
}

export default Header;