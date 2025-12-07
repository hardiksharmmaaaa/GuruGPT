import React from 'react';
import './Sidepanel.css';

const Sidepanel = ({ isOpen, togglePanel, children }) => {
  return (
    <div className={`sidepanel ${isOpen ? 'open' : 'closed'}`}>
      <button onClick={togglePanel} className="toggle-btn">
        {isOpen ? '<' : '>'}
      </button>
      <div className="sidepanel-content">
        {children}
      </div>
    </div>
  );
};

export default Sidepanel;