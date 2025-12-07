import React, { useState } from 'react';
import Editor from 'react-simple-code-editor';
import { highlight, languages } from 'prismjs/components/prism-core';
import 'prismjs/components/prism-clike';
import 'prismjs/components/prism-javascript';
import 'prismjs/components/prism-python'; // Add more as needed
import 'prismjs/themes/prism.css'; // Default light theme
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { Play, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

const CodingEnvironment = ({ challenge, theme }) => {
    const [code, setCode] = useState(challenge.initial_code || '');
    const [feedback, setFeedback] = useState(null);
    const [verifying, setVerifying] = useState(false);
    const [currentLanguage, setCurrentLanguage] = useState(challenge.language || 'python');

    const handleVerify = async () => {
        setVerifying(true);
        setFeedback(null);
        try {
            const response = await axios.post(`${API_BASE_URL}/verify-challenge`, {
                user_code: code,
                problem_statement: challenge.problem_statement,
                language: currentLanguage
            });
            setFeedback(response.data);
        } catch (error) {
            console.error(error);
            setFeedback({ is_correct: false, feedback: "Error verifying code. Please try again." });
        } finally {
            setVerifying(false);
        }
    };

    // Determine Prism language object
    const getLanguage = (lang) => {
        const l = lang?.toLowerCase();
        if (l === 'python') return languages.python;
        if (l === 'js' || l === 'javascript' || l === 'typescript') return languages.javascript;
        if (l === 'java') return languages.clike; // Prism Java might need import, validation handles it safely
        return languages.clike;
    };

    const supportedLanguages = ['python', 'javascript', 'java', 'cpp', 'csharp', 'go', 'rust', 'typescript'];

    return (
        <div className="flex flex-col gap-6 mt-6 w-full">
            <div className="bg-white dark:bg-slate-800 rounded-xl shadow-sm border border-slate-200 dark:border-slate-700 overflow-hidden">
                <div className="bg-slate-50 dark:bg-slate-900/50 p-4 border-b border-slate-200 dark:border-slate-700 flex flex-wrap gap-4 items-center justify-between">
                    <div className="flex items-center gap-6">
                        <h3 className="font-semibold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                            <span className="w-2 h-2 rounded-full bg-blue-500"></span>
                            Coding Challenge
                        </h3>

                        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 shadow-sm">
                            <span className="text-xs font-medium text-slate-500 dark:text-slate-400 uppercase tracking-wider">Language:</span>
                            <select
                                value={currentLanguage}
                                onChange={(e) => setCurrentLanguage(e.target.value)}
                                className="text-sm font-medium bg-transparent text-slate-800 dark:text-slate-200 border-none outline-none focus:ring-0 cursor-pointer"
                            >
                                {supportedLanguages.map(lang => (
                                    <option key={lang} value={lang} className="dark:bg-slate-800">
                                        {lang.charAt(0).toUpperCase() + lang.slice(1)}
                                    </option>
                                ))}
                            </select>
                        </div>
                    </div>
                </div>

                <div className="p-6 border-b border-slate-200 dark:border-slate-700">
                    <h4 className="text-sm font-medium text-slate-500 dark:text-slate-400 mb-2 uppercase tracking-wide">Problem</h4>
                    <div className="prose dark:prose-invert max-w-none text-slate-800 dark:text-slate-200">
                        <ReactMarkdown>{challenge.problem_statement}</ReactMarkdown>
                    </div>
                </div>

                <div className="flex flex-col h-[400px]">
                    <div className="flex-1 overflow-auto bg-[#f5f2f0] dark:bg-[#2d2d2d] font-mono text-sm relative">
                        <Editor
                            value={code}
                            onValueChange={setCode}
                            highlight={code => highlight(code, getLanguage(challenge.language) || languages.clike)}
                            padding={24}
                            style={{
                                fontFamily: '"Fira Code", "Fira Mono", monospace',
                                fontSize: 14,
                                minHeight: '100%',
                            }}
                            className="min-h-full"
                            textareaClassName="focus:outline-none"
                        />
                    </div>
                </div>

                <div className="p-4 bg-slate-50 dark:bg-slate-900/50 border-t border-slate-200 dark:border-slate-700 flex justify-end">
                    <button
                        onClick={handleVerify}
                        disabled={verifying}
                        className={`flex items-center gap-2 px-6 py-2 rounded-lg font-medium text-white transition-all
                            ${verifying
                                ? 'bg-indigo-400 cursor-not-allowed'
                                : 'bg-indigo-600 hover:bg-indigo-700 shadow-md hover:shadow-lg active:scale-95'
                            }`}
                    >
                        {verifying ? (
                            <>
                                <Loader2 className="w-4 h-4 animate-spin" />
                                Verifying...
                            </>
                        ) : (
                            <>
                                <Play className="w-4 h-4 fill-current" />
                                Run & Verify
                            </>
                        )}
                    </button>
                </div>
            </div>

            {feedback && (
                <div className={`rounded-xl p-6 border animate-in fade-in slide-in-from-top-4 duration-300
                    ${feedback.is_correct
                        ? 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800'
                        : 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800'
                    }`}
                >
                    <div className="flex items-start gap-3">
                        {feedback.is_correct ? (
                            <CheckCircle className="w-6 h-6 text-green-600 dark:text-green-400 shrink-0 mt-0.5" />
                        ) : (
                            <AlertCircle className="w-6 h-6 text-red-600 dark:text-red-400 shrink-0 mt-0.5" />
                        )}
                        <div>
                            <h4 className={`font-semibold text-lg mb-1
                                ${feedback.is_correct ? 'text-green-900 dark:text-green-100' : 'text-red-900 dark:text-red-100'}
                            `}>
                                {feedback.is_correct ? 'Correct Solution!' : 'Not Quite Right'}
                            </h4>
                            <p className={`${feedback.is_correct ? 'text-green-800 dark:text-green-200' : 'text-red-800 dark:text-red-200'}`}>
                                {feedback.feedback}
                            </p>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default CodingEnvironment;
