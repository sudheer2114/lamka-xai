import { useState } from 'react';
import { CheckCircle2, AlertCircle, ChevronRight, RefreshCw, Calculator, Sparkles, Loader2 } from 'lucide-react';
import { getRecommendations } from '../services/api';

export default function EligibilityWizard() {
    const [step, setStep] = useState(0);
    const [answers, setAnswers] = useState({});
    const [matches, setMatches] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const questions = [
        {
            id: 'occupation',
            text: "What is your primary occupation?",
            options: ["Farmer", "Student", "Unemployed", "Self-employed", "Other"]
        },
        {
            id: 'state',
            text: "Which state do you belong to?",
            options: ["Telangana", "Andhra Pradesh", "Karnataka", "Maharashtra", "Other"]
        },
        {
            id: 'category',
            text: "Attributes that apply to you:",
            options: ["BPL (Below Poverty Line)", "SC/ST", "Minority", "Women", "None of above"],
            multi: true
        },
        {
            id: 'age',
            text: "What is your age group?",
            options: ["Below 18", "18-25", "26-50", "Above 60"]
        },
        {
            id: 'income',
            text: "Annual Family Income:",
            options: ["Below ₹1 Lakh", "₹1L - ₹2.50L", "₹2.5L - ₹5L", "Above ₹5L"]
        }
    ];

    const handleAnswer = (answer) => {
        const currentQ = questions[step];
        let newAnswers = { ...answers };

        if (currentQ.multi) {
            const currentList = newAnswers[currentQ.id] || [];
            if (currentList.includes(answer)) {
                newAnswers[currentQ.id] = currentList.filter(a => a !== answer);
            } else {
                newAnswers[currentQ.id] = [...currentList, answer];
            }
        } else {
            newAnswers[currentQ.id] = answer;
        }

        setAnswers(newAnswers);
    };

    const nextStep = () => {
        if (step < questions.length - 1) {
            setStep(step + 1);
        } else {
            checkEligibility();
        }
    };

    const checkEligibility = async () => {
        setLoading(true);
        setError(null);
        try {
            const response = await getRecommendations(answers);
            setMatches(response.recommendations || []);
            setStep(questions.length);
        } catch (err) {
            console.error(err);
            setError("Failed to analyze eligibility. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    const reset = () => {
        setStep(0);
        setAnswers({});
        setMatches([]);
        setError(null);
    };

    // Result View
    if (step === questions.length || loading) {
        return (
            <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700 text-center animate-in fade-in zoom-in min-h-[400px] flex flex-col items-center justify-center">
                {loading ? (
                    <div className="text-center">
                        <div className="w-16 h-16 bg-blue-500/20 rounded-full flex items-center justify-center mx-auto mb-4 relative">
                            <Sparkles className="w-8 h-8 text-blue-400 animate-pulse" />
                            <div className="absolute inset-0 border-4 border-blue-500/30 border-t-blue-500 rounded-full animate-spin"></div>
                        </div>
                        <h3 className="text-xl font-bold text-white mb-2">Analyzing Profile...</h3>
                        <p className="text-slate-400">Our AI is matching your details against government schemes.</p>
                    </div>
                ) : error ? (
                    <div className="text-center">
                        <div className="w-16 h-16 bg-red-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
                            <AlertCircle className="w-8 h-8 text-red-400" />
                        </div>
                        <h3 className="text-xl font-bold text-white mb-2">Analysis Failed</h3>
                        <p className="text-red-300 mb-6">{error}</p>
                        <button onClick={reset} className="px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded-lg text-white">Try Again</button>
                    </div>
                ) : (
                    <div className="w-full">
                        <div className="w-16 h-16 bg-green-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
                            <CheckCircle2 className="w-8 h-8 text-green-400" />
                        </div>
                        <h3 className="text-xl font-bold text-white mb-2">Eligibility Check Complete!</h3>
                        <p className="text-slate-400 mb-6">Based on your profile, we found {matches.length} matches:</p>

                        <div className="space-y-3 mb-6 text-left max-h-[300px] overflow-y-auto pr-2 custom-scrollbar">
                            {matches.length > 0 ? matches.map((m, idx) => (
                                <div key={idx} className="bg-slate-700/50 p-4 rounded-lg border border-slate-600 hover:border-blue-500/50 transition-colors">
                                    {/* Handle both string format (legacy) and object format (AI) */}
                                    <div className="flex items-start gap-3">
                                        <div className="mt-1 w-2 h-2 bg-blue-400 rounded-full flex-shrink-0" />
                                        <div>
                                            <span className="text-white font-medium block">
                                                {typeof m === 'string' ? m : (m.scheme_name || m.scheme_id)}
                                            </span>
                                            {/* AI Reason */}
                                            {m.reason && (
                                                <p className="text-xs text-slate-400 mt-1 italic border-l-2 border-slate-600 pl-2">
                                                    "{m.reason}"
                                                </p>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            )) : (
                                <div className="bg-slate-700/50 p-4 rounded-lg border border-slate-600 text-slate-400 text-center">
                                    No specific schemes matched, but you might be eligible for general welfare schemes.
                                </div>
                            )}
                        </div>

                        <button
                            onClick={reset}
                            className="flex items-center gap-2 mx-auto px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded-lg text-slate-300 transition-colors"
                        >
                            <RefreshCw className="w-4 h-4" /> Check Again
                        </button>
                    </div>
                )}
            </div>
        );
    }

    const currentQ = questions[step];

    return (
        <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700 min-h-[400px] flex flex-col">
            <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold text-white flex items-center gap-2">
                    <Calculator className="w-5 h-5 text-purple-400" /> Eligibility Wizard
                </h3>
                <span className="text-xs font-medium px-2 py-1 bg-slate-700 rounded-full text-slate-400">
                    Step {step + 1}/{questions.length}
                </span>
            </div>

            <div className="mb-6 flex-1">
                <h4 className="text-lg text-white mb-4">{currentQ.text}</h4>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {currentQ.options.map((opt) => {
                        const isSelected = currentQ.multi
                            ? (answers[currentQ.id] || []).includes(opt)
                            : answers[currentQ.id] === opt;

                        return (
                            <button
                                key={opt}
                                onClick={() => handleAnswer(opt)}
                                className={`p-3 rounded-xl border text-left transition-all ${isSelected
                                        ? 'bg-blue-600 border-blue-500 text-white shadow-lg shadow-blue-500/20'
                                        : 'bg-slate-700/30 border-slate-600 text-slate-300 hover:bg-slate-700'
                                    }`}
                            >
                                {opt}
                            </button>
                        );
                    })}
                </div>
            </div>

            <div className="flex justify-end pt-4 border-t border-slate-700/50">
                <button
                    onClick={nextStep}
                    disabled={!answers[currentQ.id] || (Array.isArray(answers[currentQ.id]) && answers[currentQ.id].length === 0)}
                    className="flex items-center gap-2 px-6 py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg transition-colors shadow-lg shadow-blue-500/20"
                >
                    {step === questions.length - 1 ? 'Analyze' : 'Next'} <ChevronRight className="w-4 h-4" />
                </button>
            </div>
        </div>
    );
}
