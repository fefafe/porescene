document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".ps-carousel").forEach(initCarousel);
});

// Inline icons so no external asset is needed. "currentColor" lets them
// inherit the button's text color for light/dark themes (same approach as
// copybutton.js).
const PLAY_ICON =
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" ' +
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true">' +
    '<polygon points="6 3 20 12 6 21 6 3"></polygon>' +
    "</svg>";
const PAUSE_ICON =
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" ' +
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true">' +
    '<rect x="6" y="4" width="4" height="16"></rect>' +
    '<rect x="14" y="4" width="4" height="16"></rect>' +
    "</svg>";

function initCarousel(root) {
    const slides = Array.from(root.querySelectorAll(".ps-carousel-slide"));
    const dotsContainer = root.querySelector(".ps-carousel-dots");
    const prevBtn = root.querySelector(".ps-carousel-prev");
    const nextBtn = root.querySelector(".ps-carousel-next");
    if (slides.length === 0) return;

    // Optional per-load shuffle (``:shuffle:`` in the directive). The static
    // HTML keeps the authored order, so without JavaScript the carousel
    // degrades to the authored sequence. Fisher-Yates on the slides array,
    // then re-append the nodes in the new order and activate the new first
    // slide.
    const track = root.querySelector(".ps-carousel-track");
    if (root.dataset.shuffle && track) {
        for (let i = slides.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [slides[i], slides[j]] = [slides[j], slides[i]];
        }
        slides.forEach((slide) => {
            slide.classList.remove("is-active");
            track.appendChild(slide);
        });
        slides[0].classList.add("is-active");
    }

    let index = Math.max(
        slides.findIndex((slide) => slide.classList.contains("is-active")),
        0
    );

    const dots = slides.map((_, i) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.className = "ps-carousel-dot";
        dot.setAttribute("aria-label", `Go to slide ${i + 1}`);
        dot.addEventListener("click", () => goTo(i));
        dotsContainer.appendChild(dot);
        return dot;
    });

    function goTo(i) {
        slides[index].classList.remove("is-active");
        dots[index].classList.remove("is-active");
        index = (i + slides.length) % slides.length;
        slides[index].classList.add("is-active");
        dots[index].classList.add("is-active");
    }

    prevBtn?.addEventListener("click", () => goTo(index - 1));
    nextBtn?.addEventListener("click", () => goTo(index + 1));
    goTo(index);

    // Autoplay can be stopped for three reasons, tracked separately:
    // - userPaused: the reader paused via the toggle; latches until clicked again.
    // - hoverPaused / focusPaused: transient; the timer resumes on its own
    //   once the mouse or keyboard focus leaves the carousel.
    // The toggle icon reflects the *effective* state (pause bars while the
    // timer runs, a play triangle while stopped); styling distinguishes a
    // transient stop (dimmed triangle) from an explicit pause (solid,
    // brand-colored triangle).
    const intervalMs = Number(root.dataset.interval) || 5000;
    let timer = null;
    let userPaused = false;
    let hoverPaused = false;
    let focusPaused = false;
    const isPlaying = () => !userPaused && !hoverPaused && !focusPaused;

    const toggleBtn = document.createElement("button");
    toggleBtn.type = "button";
    toggleBtn.className = "ps-carousel-toggle";
    root.insertBefore(toggleBtn, dotsContainer);

    function sync() {
        const playing = isPlaying();
        if (playing && timer === null) {
            timer = setInterval(() => goTo(index + 1), intervalMs);
        } else if (!playing && timer !== null) {
            clearInterval(timer);
            timer = null;
        }
        toggleBtn.innerHTML = playing ? PAUSE_ICON : PLAY_ICON;
        toggleBtn.classList.toggle("is-paused", !playing && userPaused);
        toggleBtn.classList.toggle("is-transient", !playing && !userPaused);
        const label = playing
            ? "Pause automatic slide rotation"
            : userPaused
              ? "Resume automatic slide rotation"
              : "Slide rotation paused while hovering or focused; activate to resume it";
        toggleBtn.setAttribute("aria-label", label);
        toggleBtn.title = playing
            ? "Pause"
            : userPaused
              ? "Play"
              : "Paused while hovering or focused";
    }

    // Clicking does what the icon shows: the pause bars latch a pause, the play
    // triangle starts the rotation, whatever stopped it. Clearing the transient
    // flags lets it run under a resting pointer, until the pointer or keyboard
    // focus enters again.
    toggleBtn.addEventListener("click", () => {
        userPaused = isPlaying();
        hoverPaused = false;
        focusPaused = false;
        sync();
    });

    // Only a mouse can hover. A tap also fires enter events, right before its
    // click, and would stop the rotation before the toggle sees the click.
    root.addEventListener("pointerenter", (e) => {
        if (e.pointerType !== "mouse") return;
        hoverPaused = true;
        sync();
    });
    root.addEventListener("pointerleave", () => {
        hoverPaused = false;
        sync();
    });
    // Keyboard focus pauses as well, except on the toggle itself: a reader
    // who tabbed to the toggle and activated "play" expects rotation to run.
    // A mouse click also moves the focus into the carousel, where it stays after
    // the pointer has left; ":focus-visible" tells it apart from keyboard focus.
    root.addEventListener("focusin", (e) => {
        focusPaused = e.target !== toggleBtn && e.target.matches(":focus-visible");
        sync();
    });
    root.addEventListener("focusout", (e) => {
        if (!root.contains(e.relatedTarget) || e.relatedTarget === toggleBtn) {
            focusPaused = false;
            sync();
        }
    });

    root.setAttribute("tabindex", "0");
    root.addEventListener("keydown", (e) => {
        if (e.key === "ArrowLeft") goTo(index - 1);
        if (e.key === "ArrowRight") goTo(index + 1);
    });

    sync();
}
