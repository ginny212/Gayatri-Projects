/**
 * Mumbai Roommate Finder — Swipe Card Drag Physics Controller
 * Handles touch and mouse drag coordinates, card rotation, and overlay stamps.
 */

function initSwipePhysics(card, onSwipeLeft, onSwipeRight) {
  let startX = 0;
  let startY = 0;
  let currentX = 0;
  let currentY = 0;
  let isDragging = false;

  const SWIPE_THRESHOLD = 150; // pixels to trigger swipe
  
  const stampLike = card.querySelector('.stamp-badge.like');
  const stampNope = card.querySelector('.stamp-badge.nope');

  // Event Listeners for mouse and touch
  card.addEventListener('pointerdown', onDragStart);

  function onDragStart(e) {
    // Skip if clicking buttons or expanders
    if (e.target.closest('.control-btn') || e.target.closest('.compatibility-expansion-btn') || e.target.closest('.compatibility-drawer')) {
      return;
    }
    
    isDragging = true;
    startX = e.clientX;
    startY = e.clientY;
    
    card.classList.remove('snap-back');
    card.style.transition = 'none';

    document.addEventListener('pointermove', onDragMove);
    document.addEventListener('pointerup', onDragEnd);
    
    // Prevent default drag and drop
    card.releasePointerCapture(e.pointerId);
  }

  function onDragMove(e) {
    if (!isDragging) return;
    
    currentX = e.clientX - startX;
    currentY = e.clientY - startY;

    // Calculate rotation angle based on horizontal drag
    // Rotates up to ~25 degrees
    const rotation = currentX / 15;
    
    // Apply hardware-accelerated translation and rotation
    card.style.transform = `translate3d(${currentX}px, ${currentY}px, 0) rotate(${rotation}deg)`;

    // Calculate opacity for the stamps
    if (currentX > 0) {
      // Swiping Right (Like)
      const opacity = Math.min(1, currentX / 100);
      if (stampLike) stampLike.style.opacity = opacity;
      if (stampNope) stampNope.style.opacity = 0;
    } else {
      // Swiping Left (Nope)
      const opacity = Math.min(1, -currentX / 100);
      if (stampNope) stampNope.style.opacity = opacity;
      if (stampLike) stampLike.style.opacity = 0;
    }
  }

  function onDragEnd() {
    if (!isDragging) return;
    isDragging = false;

    document.removeEventListener('pointermove', onDragMove);
    document.removeEventListener('pointerup', onDragEnd);

    // Check if drag threshold was exceeded
    if (currentX > SWIPE_THRESHOLD) {
      // Fly Right (Like)
      card.style.transition = 'transform 0.4s ease-out, opacity 0.4s ease-out';
      card.classList.add('fly-right');
      if (stampLike) stampLike.style.opacity = 1;
      setTimeout(() => {
        card.remove();
        if (typeof onSwipeRight === 'function') onSwipeRight(card);
      }, 300);
    } else if (currentX < -SWIPE_THRESHOLD) {
      // Fly Left (Nope)
      card.style.transition = 'transform 0.4s ease-out, opacity 0.4s ease-out';
      card.classList.add('fly-left');
      if (stampNope) stampNope.style.opacity = 1;
      setTimeout(() => {
        card.remove();
        if (typeof onSwipeLeft === 'function') onSwipeLeft(card);
      }, 300);
    } else {
      // Snap Back to Center
      card.classList.add('snap-back');
      card.style.transform = 'translate3d(0, 0, 0) rotate(0deg)';
      if (stampLike) stampLike.style.opacity = 0;
      if (stampNope) stampNope.style.opacity = 0;
      
      // Reset transition after animation completes
      setTimeout(() => {
        card.style.transition = '';
      }, 400);
    }
  }
}
