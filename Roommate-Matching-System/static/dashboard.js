/**
 * Mumbai Roommate Finder — Dashboard Logic & App Orchestration
 * Manages tabs, loads candidates, binds swipe callbacks, updates chats/profiles, and simulates messages.
 */

let currentUser = null;
let candidateQueue = [];
let activeMatchId = null;
let chatTimer = null;

document.addEventListener('DOMContentLoaded', function() {
  // Load current user profiles first
  loadUserProfile();
  
  // Switch to home tab initially
  switchTab('home');

  // Key press shortcuts for swipes
  document.addEventListener('keydown', function(e) {
    const activePanel = document.querySelector('.panel-section.active');
    if (activePanel && activePanel.id === 'panel-home') {
      if (e.key === 'ArrowLeft') {
        swipeLeftButton();
      } else if (e.key === 'ArrowRight') {
        swipeRightButton();
      } else if (e.key === 'i' || e.key === 'I') {
        toggleCompatibilityPanel();
      }
    }
  });
});

// Switch Tab logic
function switchTab(tabName) {
  const sections = document.querySelectorAll('.panel-section');
  sections.forEach(sec => sec.classList.remove('active'));

  const tabBtns = document.querySelectorAll('.nav-tab-btn');
  tabBtns.forEach(btn => btn.classList.remove('active'));

  // Enable active tab
  document.getElementById(`panel-${tabName}`).classList.add('active');
  document.getElementById(`nav-btn-${tabName}`).classList.add('active');

  // Refresh tab specific contents
  if (tabName === 'home') {
    // If deck empty, reload candidates
    const stack = document.getElementById('deckCardsStack');
    if (!stack.querySelector('.swipe-card')) {
      loadCandidates();
    }
  } else if (tabName === 'chats') {
    loadMatches();
  }
}

// Fetch user profile from session/backend
function loadUserProfile() {
  fetch('/api/me')
    .then(res => {
      if (!res.ok) throw new Error("Not logged in");
      return res.json();
    })
    .then(user => {
      currentUser = user;
      
      // Update header avatar
      document.getElementById('headerUserAvatar').src = user.avatar || '/static/avatar_anjali.png';
      document.getElementById('matchMyAvatar').src = user.avatar || '/static/avatar_anjali.png';

      // Update Profile Panel
      document.getElementById('profileUserAvatar').src = user.avatar || '/static/avatar_anjali.png';
      document.getElementById('profileUserFullname').textContent = user.fullname || 'Anonymous User';
      document.getElementById('profileUserJob').textContent = user.occupation || 'Professional';
      document.getElementById('profileUserUsername').textContent = user.username;
      document.getElementById('profileUserAge').textContent = user.age || 'N/A';
      document.getElementById('profileUserGender').textContent = user.gender || 'N/A';
      document.getElementById('profileUserLoc').textContent = user.preferred_location || 'Powai';
      document.getElementById('profileUserBudget').textContent = user.rent_budget || '₹10,000–₹15,000';
      document.getElementById('profileUserBedtime').textContent = user.bedtime || '10 PM – 12 AM';

      // Load candidates deck
      loadCandidates();
    })
    .catch(err => {
      console.error(err);
      // Redirect to onboard if profile not set
      window.location.href = '/onboard';
    });
}

// Fetch swipe candidates from backend
function loadCandidates() {
  const stack = document.getElementById('deckCardsStack');
  stack.innerHTML = '<div style="text-align:center; padding-top:200px; color:#555;"><i class="fas fa-spinner fa-spin fa-2x"></i><p style="margin-top:10px;">Finding roommates...</p></div>';

  fetch('/api/candidates')
    .then(res => res.json())
    .then(data => {
      stack.innerHTML = ''; // Clear spinner
      candidateQueue = data.candidates || [];
      
      if (candidateQueue.length === 0) {
        renderEmptyDeckState();
      } else {
        // Render top cards
        // To show overlaps, we will render card deck stack
        // render top 3 cards for layering depth
        const count = Math.min(3, candidateQueue.length);
        for (let i = count - 1; i >= 0; i--) {
          renderCard(candidateQueue[i], i === 0);
        }
      }
    })
    .catch(err => {
      console.error("Error loading candidates:", err);
      renderEmptyDeckState();
    });
}

function renderEmptyDeckState() {
  const stack = document.getElementById('deckCardsStack');
  stack.innerHTML = `
    <div class="deck-empty-state">
      <h3 class="bebas-font" style="font-size: 38px; color: #FFD60A; margin-bottom: 10px;">NO ONE NEW NEARBY</h3>
      <p style="color: #666; font-size: 15px;">Try expanding your budget or changing preferred localities in settings!</p>
      <button class="btn-gradient bebas-font" style="margin-top:25px; height:44px; width:180px; font-size:16px;" onclick="switchTab('profile')">Change Settings</button>
    </div>
  `;
}

// Render single card inside deck
function renderCard(candidate, isTopCard) {
  const stack = document.getElementById('deckCardsStack');
  
  const card = document.createElement('div');
  card.className = 'swipe-card';
  card.setAttribute('data-id', candidate.id);
  card.style.zIndex = isTopCard ? 10 : 5;
  if (!isTopCard) {
    card.style.transform = 'translate3d(0, 8px, 0) scale(0.96)';
    card.style.opacity = '0.8';
  }

  // Calculate lifestyle similarity percentage for display
  const similarityScore = (candidate.similarity * 100).toFixed(0);

  card.innerHTML = `
    <div class="card-photo-box">
      <div class="stamp-badge like">LIKE</div>
      <div class="stamp-badge nope">NOPE</div>
      <img src="${candidate.avatar || '/static/avatar_priya.png'}" alt="${candidate.fullname}"/>
    </div>
    <div class="card-info-box">
      <div class="card-main-meta">
        <div class="card-pct-badge">${similarityScore}% MATCH</div>
        <div class="card-name-row">
          <span class="card-name bebas-font">${candidate.fullname.split(' ')[0]}</span>
          <span class="card-age">${candidate.age}</span>
        </div>
        <div class="card-occupation">${candidate.occupation}</div>
        <div class="card-bio">${candidate.bio}</div>
      </div>
      
      <!-- Drawer toggler -->
      <div class="compatibility-expansion-btn" onclick="event.stopPropagation(); toggleCompatibilityPanel(this)">
        <i class="fas fa-chevron-up"></i>
      </div>

      <!-- Expandable Compatibility Stats -->
      <div class="compatibility-drawer">
        <div class="drawer-title bebas-font">Compatibility Profile</div>
        
        <div class="compat-bar-group">
          <div class="compat-bar-label">
            <span>Cleanliness Preference</span>
            <span>${candidate.cleaning_freq === currentUser.cleaning_freq ? 'Matched ✓' : 'Partial'}</span>
          </div>
          <div class="compat-bar-track">
            <div class="compat-bar-fill" style="width: ${candidate.cleaning_freq === currentUser.cleaning_freq ? '100%' : '50%'}"></div>
          </div>
        </div>

        <div class="compat-bar-group">
          <div class="compat-bar-label">
            <span>Bedtime routine</span>
            <span>${candidate.bedtime === currentUser.bedtime ? 'Matched ✓' : 'Partial'}</span>
          </div>
          <div class="compat-bar-track">
            <div class="compat-bar-fill" style="width: ${candidate.bedtime === currentUser.bedtime ? '100%' : '40%'}"></div>
          </div>
        </div>

        <div class="compat-bar-group">
          <div class="compat-bar-label">
            <span>Rent Budget Match</span>
            <span>${candidate.rent_budget === currentUser.rent_budget ? 'Perfect ✓' : 'Close'}</span>
          </div>
          <div class="compat-bar-track">
            <div class="compat-bar-fill" style="width: ${candidate.rent_budget === currentUser.rent_budget ? '100%' : '60%'}"></div>
          </div>
        </div>
      </div>
    </div>
  `;

  stack.appendChild(card);

  if (isTopCard) {
    // Bind touch/drag swipe physics
    initSwipePhysics(card, onSwipeLeft, onSwipeRight);
  }
}

// Toggle expansion drawer
function toggleCompatibilityPanel(btn) {
  const card = document.querySelector('.swipe-card:last-child');
  if (!card) return;
  const drawer = card.querySelector('.compatibility-drawer');
  const icon = card.querySelector('.compatibility-expansion-btn i');
  
  if (drawer.classList.contains('open')) {
    drawer.classList.remove('open');
    icon.className = 'fas fa-chevron-up';
  } else {
    drawer.classList.add('open');
    icon.className = 'fas fa-chevron-down';
  }
}

// Swipe Button Trigger Actions
function swipeLeftButton() {
  const card = document.querySelector('.swipe-card:last-child');
  if (!card) return;
  card.style.transition = 'transform 0.45s ease-out, opacity 0.45s ease-out';
  card.classList.add('fly-left');
  
  const stamp = card.querySelector('.stamp-badge.nope');
  if (stamp) stamp.style.opacity = 1;
  
  setTimeout(() => {
    card.remove();
    onSwipeLeft(card);
  }, 300);
}

function swipeRightButton() {
  const card = document.querySelector('.swipe-card:last-child');
  if (!card) return;
  card.style.transition = 'transform 0.45s ease-out, opacity 0.45s ease-out';
  card.classList.add('fly-right');
  
  const stamp = card.querySelector('.stamp-badge.like');
  if (stamp) stamp.style.opacity = 1;

  setTimeout(() => {
    card.remove();
    onSwipeRight(card);
  }, 300);
}

// Swipe Callback handlers
function onSwipeLeft(cardElement) {
  const candidateId = cardElement.getAttribute('data-id');
  submitSwipe(candidateId, 'pass');
  shiftQueue();
}

function onSwipeRight(cardElement) {
  const candidateId = cardElement.getAttribute('data-id');
  submitSwipe(candidateId, 'like');
  shiftQueue();
}

function submitSwipe(candidateId, action) {
  fetch('/api/swipe', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ candidate_id: candidateId, action: action })
  })
  .then(res => res.json())
  .then(data => {
    if (data.match) {
      // Trigger glowing match pop-up screen!
      document.getElementById('matchPartnerAvatar').src = data.candidate.avatar || '/static/avatar_priya.png';
      document.getElementById('itsAMatchModal').classList.add('active');
    }
  })
  .catch(err => console.error("Error submitting swipe:", err));
}

// Advance queue and add next card layer
function shiftQueue() {
  candidateQueue.shift();
  
  // Re-render stack
  const stack = document.getElementById('deckCardsStack');
  stack.innerHTML = '';
  
  if (candidateQueue.length === 0) {
    renderEmptyDeckState();
  } else {
    const count = Math.min(3, candidateQueue.length);
    for (let i = count - 1; i >= 0; i--) {
      renderCard(candidateQueue[i], i === 0);
    }
  }
}

function closeMatchModal(goToChat) {
  document.getElementById('itsAMatchModal').classList.remove('active');
  if (goToChat) {
    switchTab('chats');
  }
}

// ==========================================================================
// CHAT & CONVERSATION PANEL HANDLERS
// ==========================================================================

function loadMatches() {
  const list = document.getElementById('myMatchesList');
  list.innerHTML = '<div style="text-align:center; padding-top:50px; color:#555;"><i class="fas fa-spinner fa-spin"></i></div>';

  fetch('/api/matches')
    .then(res => res.json())
    .then(matches => {
      if (matches.length === 0) {
        list.innerHTML = `
          <div style="text-align: center; color: #555; padding-top: 50px;">
            <i class="fas fa-heart-broken" style="font-size: 32px; margin-bottom: 12px;"></i>
            <p style="font-size: 13px;">No matches yet. Keep swiping!</p>
          </div>
        `;
        return;
      }

      list.innerHTML = '';
      matches.forEach(match => {
        const item = document.createElement('div');
        item.className = 'match-preview-item';
        if (activeMatchId === match.id) item.classList.add('active');
        item.onclick = () => selectMatch(match);

        const pct = (match.similarity * 100).toFixed(0);

        item.innerHTML = `
          <div class="match-preview-avatar">
            <img src="${match.avatar}" alt="${match.fullname}"/>
          </div>
          <div class="match-preview-info">
            <div class="match-preview-name">${match.fullname.split(' ')[0]}</div>
            <div class="match-preview-status">Compatible roommate</div>
          </div>
          <div class="match-preview-pct">${pct}%</div>
        `;
        list.appendChild(item);
      });
    })
    .catch(err => {
      console.error(err);
      list.innerHTML = '<div style="text-align:center;color:#f38ba8;padding-top:20px;">Failed to load matches</div>';
    });
}

function selectMatch(match) {
  activeMatchId = match.id;
  
  // Highlight sidebar item
  const items = document.querySelectorAll('.match-preview-item');
  items.forEach(it => it.classList.remove('active'));
  event.currentTarget.classList.add('active');

  // Load chat window header
  const header = document.getElementById('activeChatHeader');
  header.innerHTML = `
    <div class="chat-partner-profile">
      <div class="chat-partner-avatar">
        <img src="${match.avatar}" alt="${match.fullname}"/>
      </div>
      <div>
        <div class="chat-partner-name">${match.fullname}</div>
        <div class="chat-partner-pct">${(match.similarity * 100).toFixed(0)}% Roommate Match</div>
      </div>
    </div>
  `;

  loadChatMessages(match.id);
}

function loadChatMessages(matchId) {
  const box = document.getElementById('chatMessagesBox');
  
  fetch(`/api/chats/${matchId}`)
    .then(res => res.json())
    .then(messages => {
      box.innerHTML = '';
      if (messages.length === 0) {
        box.innerHTML = `
          <div class="chat-empty-state">
            <i class="far fa-comments" style="font-size: 40px; color: #222; margin-bottom: 12px;"></i>
            <p>Say hello to your new match!</p>
          </div>
        `;
        return;
      }

      messages.forEach(msg => {
        const bubble = document.createElement('div');
        bubble.className = `message-bubble ${msg.sender_id === currentUser.id ? 'outgoing' : 'incoming'}`;
        bubble.textContent = msg.message;
        box.appendChild(bubble);
      });

      // Scroll to bottom
      box.scrollTop = box.scrollHeight;
    })
    .catch(err => console.error("Error loading chat logs:", err));
}

function handleChatEnter(e) {
  if (e.key === 'Enter') {
    sendMessage();
  }
}

function sendMessage() {
  const input = document.getElementById('chatMessageInput');
  const text = input.value.trim();
  if (!text || !activeMatchId) return;

  input.value = '';

  // Append outgoing bubble locally instantly for speed
  const box = document.getElementById('chatMessagesBox');
  const bubble = document.createElement('div');
  bubble.className = 'message-bubble outgoing';
  bubble.textContent = text;
  
  const emptyState = box.querySelector('.chat-empty-state');
  if (emptyState) emptyState.remove();

  box.appendChild(bubble);
  box.scrollTop = box.scrollHeight;

  fetch(`/api/chats/${activeMatchId}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: text })
  })
  .then(res => res.json())
  .then(() => {
    // Refresh history
    loadChatMessages(activeMatchId);

    // Schedule automated chat reply from the roommate after 1.5s
    if (chatTimer) clearTimeout(chatTimer);
    chatTimer = setTimeout(() => triggerRoommateAutoReply(activeMatchId), 1500);
  })
  .catch(err => console.error("Error sending message:", err));
}

function triggerRoommateAutoReply(matchId) {
  if (activeMatchId !== matchId) return;

  fetch(`/api/chats/${matchId}/reply`, { method: 'POST' })
    .then(res => res.json())
    .then(() => {
      // Reload message logs
      loadChatMessages(matchId);
    })
    .catch(err => console.error("Error triggering auto-reply:", err));
}
