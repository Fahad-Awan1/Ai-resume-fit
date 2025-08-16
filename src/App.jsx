import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

import FileUpload from './components/FileUpload';
import JobDescriptionInput from './components/JobDescriptionInput';
import MatchScore from './components/MatchScore';
import KeywordAnalysis from './components/KeywordAnalysis';
import AISuggestions from './components/AISuggestions';

function App() {
  const [resume, setResume] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [fileName, setFileName] = useState('');

  const handleAnalyze = async () => {
    if (!resume || !jobDescription) {
      alert('Please upload a resume and paste the job description.');
      return;
    }
    setLoading(true);
    setAnalysis(null); // Clear previous results
    const formData = new FormData();
    formData.append('resume', resume);
    formData.append('jobDescription', jobDescription);

    try {
      const response = await axios.post('http://127.0.0.1:5000/api/analyze', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      setAnalysis(response.data);
    } catch (error) {
      console.error("Error analyzing resume:", error);
      alert('An error occurred while analyzing your resume.');
    }
    setLoading(false);
  };

  return (
   <div className="App">
      <header className="App-header">
        <h1>AI ResumeFit</h1>
        <p>Get AI-powered tips to improve your resume's match with a job posting.</p>
      </header>
      <main>
        <div className="card">
          <div className="input-section">
            <FileUpload setResume={setResume} setFileName={setFileName} fileName={fileName} />
            <JobDescriptionInput setJobDescription={setJobDescription} />
          </div>
        </div>
        
        <button onClick={handleAnalyze} disabled={loading || !resume || !jobDescription} className="analyze-button">
          {loading ? 'Analyzing...' : 'Analyze My Resume'}
        </button>
        
        {loading && (
          <div className="loading-container">
            <div className="spinner"></div>
          </div>
        )}

        {analysis && (
          <div className="results-section">
            {/* ADD 'result-card' CLASS HERE */}
            <div className="card result-card">
                <MatchScore score={analysis.matchScore} />
            </div>
            {/* ADD 'result-card' CLASS HERE */}
            <div className="card result-card">
                <KeywordAnalysis 
                  missingKeywords={analysis.missingKeywords} 
                  extraKeywords={analysis.extraKeywords} 
                />
            </div>
            {/* ADD 'result-card' CLASS HERE */}
            <div className="card result-card">
                <AISuggestions suggestions={analysis.aiSuggestions} />
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;