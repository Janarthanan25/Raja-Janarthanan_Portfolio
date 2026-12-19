/**
 * ADVANCED ANIMATIONS ENGINE - JANARTHANAN DEVELOPER PORTFOLIO
 * Powers GSAP Hero timeline, ScrollTrigger reveals, Three.js 3D background,
 * responsive performance optimizations, and reduced-motion accessibility.
 */

document.addEventListener('DOMContentLoaded', () => {
    // Accessibility check: Reduced motion setting
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // 1. GSAP Hero Entrance & Floating Effects (Initialize first so timeline is ready)
    initGsapAnimations(prefersReducedMotion);

    // 2. Preloader (Exact 1-second smooth intro loader)
    initPreloader(prefersReducedMotion);

    // 3. Typing Effect for Hero Subtitle
    initTypingEffect();

    // 4. Three.js 3D Background Canvas (Performance-tuned for Android/Desktop)
    initThreeCanvas(prefersReducedMotion);

    // 5. ScrollTrigger & Scroll Reveal Animations
    initScrollAnimations(prefersReducedMotion);

    // 6. Interactive 3D Card Tilt (Desktop only)
    if (!prefersReducedMotion) {
        initCardTilt();
    }

    // 7. Button Ripple Effect
    initButtonRipples();
});

function revealHeroContent() {
    document.querySelectorAll('.site-header, .hero-badge, .hero-greeting, .hero-name, .hero-typing-wrap, .hero-bio, .hero-cta-group, .hero-cta-group a, .hero-cta-group button').forEach(el => {
        el.style.opacity = '1';
        el.style.visibility = 'visible';
    });

    document.querySelectorAll('.hero-cta-group a, .hero-cta-group button').forEach(el => {
        el.style.removeProperty('transform');
        el.style.removeProperty('translate');
        el.style.removeProperty('rotate');
        el.style.removeProperty('scale');
    });
}

/* ==========================================================================
   1. PRELOADER
   ========================================================================== */
function initPreloader(prefersReducedMotion) {
    const preloader = document.getElementById('preloader');
    if (!preloader) {
        if (window.heroTimeline) window.heroTimeline.play();
        return;
    }

    if (prefersReducedMotion) {
        preloader.classList.add('loaded');
        if (window.heroTimeline) window.heroTimeline.play();
        return;
    }

    const startTime = Date.now();
    const minDisplayTime = 1000; // Exact 1-second initial loading screen with animated loader

    function dismissPreloader() {
        const elapsed = Date.now() - startTime;
        const remaining = Math.max(0, minDisplayTime - elapsed);

        setTimeout(() => {
            preloader.classList.add('loaded');
            if (window.heroTimeline) {
                window.heroTimeline.play();
            } else {
                revealHeroContent();
            }
        }, remaining);
    }

    if (document.readyState === 'complete') {
        dismissPreloader();
    } else {
        window.addEventListener('load', dismissPreloader);
    }

    // Safeguard fallback (max 1.5s)
    setTimeout(() => {
        if (!preloader.classList.contains('loaded')) {
            preloader.classList.add('loaded');
        }
        if (window.heroTimeline) {
            window.heroTimeline.play();
        }
        revealHeroContent();
    }, 1500);
}

/* ==========================================================================
   2. TYPING EFFECT
   ========================================================================== */
function initTypingEffect() {
    const typingElement = document.getElementById('typing-text');
    if (!typingElement) return;

    const phrases = [
        "Passionate About Systems & Intelligence",
        "CSE Student @ PSNACET",
        "Aspiring Full Stack Developer",
        "Python & Flask Backend Architect",
        "AI & Deep Learning Enthusiast",
        "Cloud Systems & Relational Schemas"
    ];

    let phraseIndex = 0;
    let charIndex = 0;
    let isDeleting = false;
    let typingSpeed = 85;

    function type() {
        const currentPhrase = phrases[phraseIndex];

        if (isDeleting) {
            typingElement.textContent = currentPhrase.substring(0, charIndex - 1);
            charIndex--;
            typingSpeed = 40;
        } else {
            typingElement.textContent = currentPhrase.substring(0, charIndex + 1);
            charIndex++;
            typingSpeed = 85;
        }

        if (!isDeleting && charIndex === currentPhrase.length) {
            isDeleting = true;
            typingSpeed = 1600; // Pause at end of text
        } else if (isDeleting && charIndex === 0) {
            isDeleting = false;
            phraseIndex = (phraseIndex + 1) % phrases.length;
            typingSpeed = 350; // Pause before starting next text
        }

        setTimeout(type, typingSpeed);
    }

    type();
}

/* ==========================================================================
   3. THREE.JS 3D CANVAS (Optimized for Android & Mobile)
   ========================================================================== */
function initThreeCanvas(prefersReducedMotion) {
    const canvas = document.getElementById('three-canvas');
    if (!canvas || typeof THREE === 'undefined') return;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(70, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.z = 280;

    const isMobile = window.innerWidth < 768;

    const renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        alpha: true,
        antialias: !isMobile, // Disable antialiasing on mobile to save GPU cycles
        powerPreference: 'high-performance'
    });

    // Clamp pixel ratio to 1.5 max on mobile/Android to prevent thermal throttling
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, isMobile ? 1.5 : 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    // Dynamic particle count: 80 on mobile, 200 on desktop
    const particleCount = isMobile ? 80 : 200;
    const geometry = new THREE.BufferGeometry();
    const positions = new Float32Array(particleCount * 3);
    const colors = new Float32Array(particleCount * 3);

    const colorCyan = new THREE.Color(0x00f0ff);
    const colorPurple = new THREE.Color(0x9d4edd);

    for (let i = 0; i < particleCount; i++) {
        const i3 = i * 3;
        positions[i3] = (Math.random() - 0.5) * 600;
        positions[i3 + 1] = (Math.random() - 0.5) * 600;
        positions[i3 + 2] = (Math.random() - 0.5) * 400;

        const mixedColor = colorCyan.clone().lerp(colorPurple, Math.random());
        colors[i3] = mixedColor.r;
        colors[i3 + 1] = mixedColor.g;
        colors[i3 + 2] = mixedColor.b;
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

    const material = new THREE.PointsMaterial({
        size: isMobile ? 3 : 3.5,
        vertexColors: true,
        transparent: true,
        opacity: 0.8,
        blending: THREE.AdditiveBlending
    });

    const particles = new THREE.Points(geometry, material);
    scene.add(particles);

    // Mouse & Touch Parallax
    let mouseX = 0;
    let mouseY = 0;
    let targetX = 0;
    let targetY = 0;

    window.addEventListener('mousemove', (e) => {
        mouseX = (e.clientX - window.innerWidth / 2) * 0.04;
        mouseY = (e.clientY - window.innerHeight / 2) * 0.04;
    }, { passive: true });

    // Touch event for mobile parallax
    window.addEventListener('touchmove', (e) => {
        if (e.touches.length > 0) {
            mouseX = (e.touches[0].clientX - window.innerWidth / 2) * 0.03;
            mouseY = (e.touches[0].clientY - window.innerHeight / 2) * 0.03;
        }
    }, { passive: true });

    // Pause rendering when tab is hidden to save mobile battery
    let isTabVisible = true;
    document.addEventListener('visibilitychange', () => {
        isTabVisible = !document.hidden;
    });

    // Render loop
    function animate() {
        requestAnimationFrame(animate);

        if (!isTabVisible) return;

        if (!prefersReducedMotion) {
            targetX += (mouseX - targetX) * 0.04;
            targetY += (mouseY - targetY) * 0.04;

            particles.rotation.y += 0.0006;
            particles.rotation.x += 0.0003;
            particles.position.x = targetX * 0.25;
            particles.position.y = -targetY * 0.25;
        }

        renderer.render(scene, camera);
    }
    animate();

    // Window Resize Handler
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    }, { passive: true });
}

/* ==========================================================================
   4. GSAP HERO ENTRANCE & FLOATING EFFECTS
   ========================================================================== */
function initGsapAnimations(prefersReducedMotion) {
    if (typeof gsap === 'undefined') return;

    if (prefersReducedMotion) {
        gsap.set('.site-header, .hero-badge, .hero-greeting, .hero-name, .hero-typing-wrap, .hero-bio, .hero-cta-group, .avatar-wrapper, .hero-stats .stat-item', {
            opacity: 1,
            y: 0,
            scale: 1
        });
        return;
    }

    // Ensure site header is immediately visible and never hidden by animations
    const siteHeaderEl = document.querySelector('.site-header');
    if (siteHeaderEl) {
        siteHeaderEl.style.opacity = '1';
        siteHeaderEl.style.visibility = 'visible';
        siteHeaderEl.style.transform = 'none';
    }

    // Hero Timeline
    window.heroTimeline = gsap.timeline({
        paused: true,
        defaults: { ease: 'power3.out' },
        onComplete: revealHeroContent
    });

    window.heroTimeline
        .from('.hero-badge', {
            y: 20,
            opacity: 0,
            duration: 0.6
        })
        .from('.hero-greeting', {
            y: 20,
            opacity: 0,
            duration: 0.6,
            ease: 'back.out(1.5)'
        }, '-=0.3')
        .from('.hero-name', {
            y: 35,
            opacity: 0,
            duration: 0.85
        }, '-=0.3')
        .from('.hero-typing-wrap', {
            y: 20,
            opacity: 0,
            duration: 0.5
        }, '-=0.4')
        .from('.hero-bio', {
            y: 25,
            opacity: 0,
            duration: 0.65
        }, '-=0.3')
        .from('.hero-cta-group a, .hero-cta-group button', {
            y: 25,
            opacity: 0,
            stagger: 0.12,
            duration: 0.6
        }, '-=0.3')
        .from('.avatar-wrapper', {
            scale: 0.85,
            opacity: 0,
            duration: 0.9,
            ease: 'back.out(1.4)'
        }, '-=0.7')
        .from('.hero-floating-pill', {
            scale: 0.6,
            opacity: 0,
            stagger: 0.2,
            duration: 0.6,
            ease: 'back.out(1.8)'
        }, '-=0.4')
        .from('.hero-stats .stat-item', {
            y: 20,
            opacity: 0,
            stagger: 0.1,
            duration: 0.5
        }, '-=0.2');

    // Auto-play immediately if preloader was already loaded or not found
    const preloader = document.getElementById('preloader');
    if (!preloader || preloader.classList.contains('loaded')) {
        window.heroTimeline.play();
    }

    // Organic sinusoidal floating animation for tech pills
    gsap.to('.pill-top', {
        y: -14,
        duration: 3.2,
        repeat: -1,
        yoyo: true,
        ease: 'sine.inOut'
    });

    gsap.to('.pill-bottom', {
        y: 12,
        duration: 3.8,
        repeat: -1,
        yoyo: true,
        ease: 'sine.inOut',
        delay: 0.4
    });
}

/* ==========================================================================
   5. SCROLLTRIGGER & SCROLL ANIMATIONS
   ========================================================================== */
function initScrollAnimations(prefersReducedMotion) {
    // Initialize AOS
    if (typeof AOS !== 'undefined') {
        AOS.init({
            duration: prefersReducedMotion ? 0 : 750,
            easing: 'ease-out-cubic',
            once: true,
            offset: 60,
            disable: prefersReducedMotion
        });
    }

    // Animated Skill Bars with Live Count-Up
    const skillBars = document.querySelectorAll('.skill-bar-fill');
    if (!skillBars.length) return;

    if (prefersReducedMotion) {
        skillBars.forEach(bar => {
            const percent = bar.getAttribute('data-percent') || '80';
            bar.style.width = percent + '%';
        });
        return;
    }

    const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const bar = entry.target;
                const percent = parseInt(bar.getAttribute('data-percent') || '80', 10);
                bar.style.width = percent + '%';

                // Find corresponding percentage text element
                const item = bar.closest('.skill-item');
                const percentText = item ? item.querySelector('.skill-percent') : null;

                if (percentText) {
                    let current = 0;
                    const duration = 1200;
                    const increment = percent / (duration / 25);
                    const timer = setInterval(() => {
                        current += increment;
                        if (current >= percent) {
                            current = percent;
                            clearInterval(timer);
                        }
                        percentText.textContent = Math.round(current) + '%';
                    }, 25);
                }

                obs.unobserve(bar);
            }
        });
    }, { threshold: 0.2 });

    skillBars.forEach(bar => observer.observe(bar));
}

/* ==========================================================================
   6. 3D PROJECT CARD TILT EFFECT (Desktop Only)
   ========================================================================== */
function initCardTilt() {
    // Only enable on desktop with pointer precision (disable on touch screens)
    if (window.matchMedia('(hover: none)').matches) return;

    const cards = document.querySelectorAll('.project-card, .service-card');
    if (!cards.length) return;

    cards.forEach(card => {
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;

            const centerX = rect.width / 2;
            const centerY = rect.height / 2;

            const rotateX = ((y - centerY) / centerY) * -6;
            const rotateY = ((x - centerX) / centerX) * 6;

            card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-6px)`;
        });

        card.addEventListener('mouseleave', () => {
            card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateY(0px)';
        });
    });
}

/* ==========================================================================
   7. BUTTON RIPPLE EFFECT
   ========================================================================== */
function initButtonRipples() {
    const rippleButtons = document.querySelectorAll('.btn-glow-primary, .btn-glass');
    rippleButtons.forEach(btn => {
        btn.addEventListener('click', function (e) {
            const rect = btn.getBoundingClientRect();
            const ripple = document.createElement('span');
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;

            ripple.style.width = ripple.style.height = `${size}px`;
            ripple.style.left = `${x}px`;
            ripple.style.top = `${y}px`;
            ripple.style.position = 'absolute';
            ripple.style.borderRadius = '50%';
            ripple.style.background = 'rgba(255, 255, 255, 0.3)';
            ripple.style.transform = 'scale(0)';
            ripple.style.animation = 'rippleEffect 0.6s linear';
            ripple.style.pointerEvents = 'none';

            btn.appendChild(ripple);
            setTimeout(() => ripple.remove(), 600);
        });
    });

    if (!document.getElementById('ripple-keyframes')) {
        const style = document.createElement('style');
        style.id = 'ripple-keyframes';
        style.textContent = `
            @keyframes rippleEffect {
                to { transform: scale(3.5); opacity: 0; }
            }
        `;
        document.head.appendChild(style);
    }
}
