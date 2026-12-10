/* ==========================================================================
   Offline Hour — Step 3 Sample Data Store (Replaced by SQLite API in Steps 5-10)
   Provides realistic student sample data and localStorage preview persistence
   so every Step 3 page feels connected and testable before backend wiring.
   ========================================================================== */

window.OfflineHourSample = (function () {
  const STORAGE_KEY = "offline_hour_step3_preview_v1";

  const CATEGORIES = [
    { slug: "reading", name: "Reading", badgeClass: "badge-cat-reading" },
    { slug: "creativity", name: "Creativity", badgeClass: "badge-cat-creativity" },
    { slug: "exercise", name: "Exercise", badgeClass: "badge-cat-exercise" },
    { slug: "learning", name: "Learning", badgeClass: "badge-cat-learning" },
    { slug: "relaxation", name: "Relaxation", badgeClass: "badge-cat-relaxation" },
    { slug: "productivity", name: "Productivity", badgeClass: "badge-cat-productivity" },
  ];

  const ACTIVITIES = [
    {
      id: 1,
      category: "reading",
      title: "Read 20 Pages of a Physical Book",
      description: "Pick up a paperback novel or non-fiction book, leave your phone in another room, and read uninterrupted.",
      estimatedMinutes: 25,
    },
    {
      id: 2,
      category: "reading",
      title: "Printed Article & Highlighter Session",
      description: "Read a printed essay, magazine piece, or textbook chapter while annotating key ideas with a pen.",
      estimatedMinutes: 20,
    },
    {
      id: 3,
      category: "reading",
      title: "Poetry or Short Story Quiet Break",
      description: "Read two short stories or a handful of poems slowly at your desk or near a window.",
      estimatedMinutes: 15,
    },
    {
      id: 4,
      category: "creativity",
      title: "Pen & Paper Free Sketching",
      description: "Draw objects around your room, geometric patterns, or quick visual notes without looking at references online.",
      estimatedMinutes: 30,
    },
    {
      id: 5,
      category: "creativity",
      title: "Handwritten Brain-Dump Journal",
      description: "Fill two notebook pages with thoughts, ideas, or reflections on how your week is going.",
      estimatedMinutes: 15,
    },
    {
      id: 6,
      category: "creativity",
      title: "Acoustic Instrument or Rhythm Practice",
      description: "Practice scales, chords, or a piece from sheet music without using phone metronome apps.",
      estimatedMinutes: 30,
    },
    {
      id: 7,
      category: "exercise",
      title: "Phone-Free Neighborhood Walk",
      description: "Leave your phone at home or tucked completely away and walk outside noticing your surroundings.",
      estimatedMinutes: 30,
    },
    {
      id: 8,
      category: "exercise",
      title: "Full-Body Mobility & Stretching",
      description: "Follow a self-guided stretch routine for neck, shoulders, hips, and back after studying.",
      estimatedMinutes: 15,
    },
    {
      id: 9,
      category: "exercise",
      title: "Bodyweight Strength Circuit",
      description: "Cycle through push-ups, squats, planks, and lunges at your own pace with zero screen breaks.",
      estimatedMinutes: 25,
    },
    {
      id: 10,
      category: "learning",
      title: "Paper Flashcard Active Recall",
      description: "Quiz yourself using handwritten index cards on key formulas, definitions, or vocabulary.",
      estimatedMinutes: 25,
    },
    {
      id: 11,
      category: "learning",
      title: "Textbook Practice Problem Set",
      description: "Solve practice exercises strictly on paper from a physical textbook or printed worksheet.",
      estimatedMinutes: 45,
    },
    {
      id: 12,
      category: "learning",
      title: "Mind-Map a Tough Topic From Memory",
      description: "Take a blank A4 sheet and diagram everything you remember about one lecture topic before checking notes.",
      estimatedMinutes: 20,
    },
    {
      id: 13,
      category: "relaxation",
      title: "Screen-Free Tea or Coffee Pause",
      description: "Brew a warm drink and sit quietly for 15 minutes without scrolling or checking notifications.",
      estimatedMinutes: 15,
    },
    {
      id: 14,
      category: "relaxation",
      title: "Box Breathing & Quiet Meditation",
      description: "Sit comfortably and practice 4-4-4-4 breathing cycles to reset attention between classes.",
      estimatedMinutes: 10,
    },
    {
      id: 15,
      category: "relaxation",
      title: "Evening Wind-Down Before Sleep",
      description: "Put your phone on charge across the room an hour before bed and unwind quietly.",
      estimatedMinutes: 40,
    },
    {
      id: 16,
      category: "productivity",
      title: "Reset & Organize Study Desk",
      description: "Clear clutter, stack textbooks, sharpen pencils, and prepare a fresh workspace for tomorrow.",
      estimatedMinutes: 20,
    },
    {
      id: 17,
      category: "productivity",
      title: "Handwrite Tomorrow's Top 3 Priorities",
      description: "Plan tomorrow's study blocks and errands on paper so your morning starts intentionally.",
      estimatedMinutes: 15,
    },
    {
      id: 18,
      category: "productivity",
      title: "Backpack & Folder Tidy-Up",
      description: "Sort loose handouts into class folders and clear old receipts or scraps from your bag.",
      estimatedMinutes: 20,
    },
  ];

  const DEFAULT_STATE = {
    user: {
      username: "Alex Rivera",
      dailyGoalMinutes: 60,
      currentStreak: 5,
      longestStreak: 12,
      todayFeaturedActivityId: 1,
    },
    dailyChallenge: {
      id: 101,
      title: "Eat One Meal Completely Screen-Free",
      description: "Leave your phone in another room or inside your bag during lunch or dinner. Focus on the meal or real-world conversation.",
      category: "relaxation",
      suggestedMinutes: 25,
      completedToday: false,
    },
    challengeHistory: [
      { dateLabel: "Today", title: "Eat One Meal Completely Screen-Free", category: "relaxation", completed: false, isToday: true },
      { dateLabel: "Yesterday", title: "Take a 20-Minute Walk Without Earbuds", category: "exercise", completed: true },
      { dateLabel: "2 days ago", title: "Handwrite Tomorrow's Study Plan", category: "productivity", completed: true },
      { dateLabel: "3 days ago", title: "Read 15 Pages Before Checking Socials", category: "reading", completed: true },
      { dateLabel: "4 days ago", title: "Sketch or Doodle for 15 Minutes", category: "creativity", completed: false },
      { dateLabel: "5 days ago", title: "Review Flashcards Without Your Phone", category: "learning", completed: true },
      { dateLabel: "6 days ago", title: "Keep Phone Outside Bedroom at Night", category: "relaxation", completed: true },
    ],
    sessions: [
      {
        id: 206,
        date: "2026-12-10",
        displayDate: "Today",
        timeRange: "09:15 AM - 09:45 AM",
        activityId: 1,
        activityTitle: "Read 20 Pages of a Physical Book",
        category: "reading",
        durationSeconds: 1800,
        pausedSeconds: 0,
        notes: "Finished Chapter 4 of Atomic Habits without reaching for my phone once.",
      },
      {
        id: 205,
        date: "2026-12-10",
        displayDate: "Today",
        timeRange: "01:10 PM - 01:25 PM",
        activityId: 13,
        activityTitle: "Screen-Free Tea or Coffee Pause",
        category: "relaxation",
        durationSeconds: 900,
        pausedSeconds: 60,
        notes: "Short midday reset between lectures. Felt much calmer afterward.",
      },
      {
        id: 204,
        date: "2026-12-09",
        displayDate: "Yesterday",
        timeRange: "05:30 PM - 06:15 PM",
        activityId: 11,
        activityTitle: "Textbook Practice Problem Set",
        category: "learning",
        durationSeconds: 2700,
        pausedSeconds: 180,
        notes: "Worked through 8 calculus problems strictly on paper.",
      },
      {
        id: 203,
        date: "2026-12-08",
        displayDate: "Dec 8",
        timeRange: "04:00 PM - 04:30 PM",
        activityId: 7,
        activityTitle: "Phone-Free Neighborhood Walk",
        category: "exercise",
        durationSeconds: 1800,
        pausedSeconds: 0,
        notes: "Left phone on my desk and walked around the campus park.",
      },
      {
        id: 202,
        date: "2026-12-07",
        displayDate: "Dec 7",
        timeRange: "07:00 PM - 07:35 PM",
        activityId: 4,
        activityTitle: "Pen & Paper Free Sketching",
        category: "creativity",
        durationSeconds: 2100,
        pausedSeconds: 120,
        notes: "Sketched buildings from memory while listening to vinyl.",
      },
      {
        id: 201,
        date: "2026-12-06",
        displayDate: "Dec 6",
        timeRange: "08:20 PM - 08:40 PM",
        activityId: 16,
        activityTitle: "Reset & Organize Study Desk",
        category: "productivity",
        durationSeconds: 1200,
        pausedSeconds: 0,
        notes: "Sorted biology handouts and cleared desk clutter for Monday.",
      },
    ],
    weeklyTrend: [
      { day: "Fri", minutes: 20, active: true },
      { day: "Sat", minutes: 35, active: true },
      { day: "Sun", minutes: 30, active: true },
      { day: "Mon", minutes: 45, active: true },
      { day: "Tue", minutes: 0, active: false },
      { day: "Wed", minutes: 45, active: true },
      { day: "Thu", minutes: 45, active: true },
    ],
  };

  function getState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return structuredClone(DEFAULT_STATE);
      return JSON.parse(raw);
    } catch (_err) {
      return structuredClone(DEFAULT_STATE);
    }
  }

  function saveState(nextState) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(nextState));
    } catch (_err) {
      // Ignore storage quota errors in preview mode
    }
  }

  function addCompletedSession(sessionEntry) {
    const state = getState();
    state.sessions.unshift(sessionEntry);
    const addedMins = Math.round(sessionEntry.durationSeconds / 60);
    const lastDay = state.weeklyTrend[state.weeklyTrend.length - 1];
    if (lastDay) {
      lastDay.minutes += addedMins;
      if (sessionEntry.durationSeconds >= 300) {
        lastDay.active = true;
      }
    }
    saveState(state);
    return state;
  }

  function toggleTodayChallenge() {
    const state = getState();
    const nextVal = !state.dailyChallenge.completedToday;
    state.dailyChallenge.completedToday = nextVal;
    if (state.challengeHistory[0] && state.challengeHistory[0].isToday) {
      state.challengeHistory[0].completed = nextVal;
    }
    saveState(state);
    return state;
  }

  function getCategoryMeta(slug) {
    return CATEGORIES.find((c) => c.slug === slug) || {
      slug: "productivity",
      name: "Custom",
      badgeClass: "badge-neutral",
    };
  }

  return {
    CATEGORIES,
    ACTIVITIES,
    getState,
    saveState,
    addCompletedSession,
    toggleTodayChallenge,
    getCategoryMeta,
  };
})();
