import React from 'react';

const AISuggestions = ({ suggestions }) => {
  // This helper function splits " **Heading**: Content " into a structured object
  const parseSuggestion = (suggestion) => {
    // Clean up the string first, removing any leftover formatting
    const cleanedSuggestion = suggestion.replace(/\*\*/g, '');
    const separatorIndex = cleanedSuggestion.indexOf(':');

    // If a colon is found, split into heading and content
    if (separatorIndex !== -1) {
      const heading = cleanedSuggestion.substring(0, separatorIndex).trim();
      const content = cleanedSuggestion.substring(separatorIndex + 1).trim();
      return { heading, content };
    }

    // If no colon is found (fallback), treat the whole thing as content
    return { heading: null, content: cleanedSuggestion };
  };

  return (
    <div className="ai-suggestions">
      <h2 className="section-header">
         <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor">
           <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 00-2.456 2.456zM16.898 20.572L16.5 21.75l-.398-1.178a3.375 3.375 0 00-2.455-2.456L12.75 18l1.178-.398a3.375 3.375 0 002.455-2.456L16.5 14.25l.398 1.178a3.375 3.375 0 002.456 2.456L20.25 18l-1.178.398a3.375 3.375 0 00-2.456 2.456z" />
         </svg>
        AI-Powered Suggestions
      </h2>
      <ul>
        {suggestions.map((suggestion, i) => {
          // Parse each suggestion string
          const { heading, content } = parseSuggestion(suggestion);
          
          return (
            <li key={i}>
              {/* Render the heading in bold, followed by the content */}
              {heading && <strong>{heading}: </strong>}
              {content}
            </li>
          );
        })}
      </ul>
    </div>
  );
};

export default AISuggestions;