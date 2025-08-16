import React from 'react';

const MatchScore = ({ score }) => {
  return (
    <div className="match-score">
      <h2 className="section-header">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="M10.5 6a7.5 7.5 0 100 15 7.5 7.5 0 000-15zM21 21l-5.197-5.197" />
        </svg>
        Resume Match Score
      </h2>
      <div className="progress-bar-container">
        <div className="progress-bar" style={{ width: `${score}%` }}>
          {score}%
        </div>
      </div>
    </div>
  );
};

export default MatchScore;