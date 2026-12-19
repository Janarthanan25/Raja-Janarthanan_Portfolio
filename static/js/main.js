/**
 * MAIN INTERACTIVITY ENGINE - JANARTHANAN DEVELOPER PORTFOLIO
 * Handles smooth navigation, mobile drawer with backdrop blur,
 * active link tracking, AJAX contact form, filters, and modals.
 */

document.addEventListener('DOMContentLoaded', () => {
    // Initialize Lucide Icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }

    // 1. Navigation, Header Scrolling & Mobile Drawer
    initNavigation();

    // 2. Back-to-Top Button
    initBackToTop();

    // 3. Project Filter System
    initProjectFilters();

    // 4. Contact Form AJAX Handler
    initContactForm();

    // 5. Project Details Modal Handler
    initProjectModal();

    // 6. Indian Standard Time (IST) Digital & Analog Clock
    initIndianClock();

    // 7. Interactive Technical Skill Filters & Modal
    initSkillFilters();

    // 8. Certificate Preview Modal
    initCertificateModal();

    // 9. Semester Mark Sheet Preview Modal
    initMarksheetModal();
});

/* ==========================================================================
   1. NAVIGATION & MOBILE DRAWER (BATRON-Inspired Modern Architecture)
   ========================================================================== */
function initNavigation() {
    const header = document.querySelector('.site-header');
    const mobileToggle = document.getElementById('mobile-nav-toggle') || document.querySelector('.mobile-nav-toggle');
    const navMenu = document.getElementById('nav-menu') || document.querySelector('.nav-menu');
    const backdrop = document.getElementById('mobile-drawer-backdrop');
    const drawerCloseBtn = document.getElementById('drawer-close-btn');

    // Sticky header shrink & frosted blur on scroll
    function handleScrollHeader() {
        const scrollY = window.pageYOffset || document.documentElement.scrollTop;
        if (scrollY > 20) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
    }
    window.addEventListener('scroll', handleScrollHeader, { passive: true });
    handleScrollHeader();

    // Mobile Drawer Controls
    function openDrawer() {
        if (!navMenu) return;
        navMenu.classList.add('open');
        if (backdrop) backdrop.classList.add('active');
        if (mobileToggle) {
            mobileToggle.classList.add('active');
            mobileToggle.setAttribute('aria-expanded', 'true');
        }
        document.body.classList.add('drawer-open');
        document.documentElement.classList.add('drawer-open');
    }

    function closeDrawer() {
        if (!navMenu) return;
        navMenu.classList.remove('open');
        if (backdrop) backdrop.classList.remove('active');
        if (mobileToggle) {
            mobileToggle.classList.remove('active');
            mobileToggle.setAttribute('aria-expanded', 'false');
        }
        document.body.classList.remove('drawer-open');
        document.documentElement.classList.remove('drawer-open');
    }

    if (mobileToggle) {
        mobileToggle.addEventListener('click', (e) => {
            e.stopPropagation();
            if (navMenu && navMenu.classList.contains('open')) {
                closeDrawer();
            } else {
                openDrawer();
            }
        });
    }

    if (drawerCloseBtn) {
        drawerCloseBtn.addEventListener('click', (e) => {
            e.preventDefault();
            closeDrawer();
        });
    }

    if (backdrop) {
        backdrop.addEventListener('click', closeDrawer);
    }

    // Close on Escape key
    window.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && navMenu && navMenu.classList.contains('open')) {
            closeDrawer();
        }
    });

    // Smooth Scrolling with Dynamic Header Offset
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const targetId = this.getAttribute('href');
            if (!targetId || targetId === '#' || targetId.length < 2) return;

            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                e.preventDefault();
                closeDrawer();

                const currentHeader = document.querySelector('.site-header');
                const headerOffset = (currentHeader ? currentHeader.offsetHeight : 64) + 12;
                const elementPosition = targetElement.getBoundingClientRect().top;
                const offsetPosition = targetId === '#home' ? 0 : (elementPosition + window.pageYOffset - headerOffset);

                window.scrollTo({
                    top: Math.max(0, offsetPosition),
                    behavior: 'smooth'
                });

                // Update active state
                document.querySelectorAll('.nav-link').forEach(link => {
                    link.classList.toggle('active', link.getAttribute('href') === targetId);
                });
            }
        });
    });

    // Active Section Highlighting with IntersectionObserver & Top Scroll Check
    const sections = document.querySelectorAll('section[id]');
    if (sections.length && 'IntersectionObserver' in window) {
        const observerOptions = {
            root: null,
            rootMargin: '-25% 0px -55% 0px',
            threshold: 0
        };

        const sectionObserver = new IntersectionObserver((entries) => {
            // When at top of page, force home to be active
            if ((window.pageYOffset || document.documentElement.scrollTop) < 150) {
                document.querySelectorAll('.nav-link').forEach(link => {
                    link.classList.toggle('active', link.getAttribute('href') === '#home');
                });
                return;
            }

            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const currentId = entry.target.getAttribute('id');
                    document.querySelectorAll('.nav-link').forEach(link => {
                        const href = link.getAttribute('href');
                        if (href === `#${currentId}`) {
                            link.classList.add('active');
                        } else if (href && href.startsWith('#')) {
                            link.classList.remove('active');
                        }
                    });
                }
            });
        }, observerOptions);

        sections.forEach(sec => sectionObserver.observe(sec));

        window.addEventListener('scroll', () => {
            if ((window.pageYOffset || document.documentElement.scrollTop) < 120) {
                document.querySelectorAll('.nav-link').forEach(link => {
                    link.classList.toggle('active', link.getAttribute('href') === '#home');
                });
            }
        }, { passive: true });
    }
}

/* ==========================================================================
   2. BACK-TO-TOP BUTTON (Visible > 400px with Footer Clearance)
   ========================================================================== */
function initBackToTop() {
    const backToTopBtn = document.getElementById('back-to-top');
    const footer = document.querySelector('.site-footer');
    if (!backToTopBtn) return;

    function handleScroll() {
        const scrollY = window.pageYOffset || document.documentElement.scrollTop;
        if (scrollY > 400) {
            backToTopBtn.classList.add('visible');
        } else {
            backToTopBtn.classList.remove('visible');
        }

        // Avoid overlapping footer on mobile and desktop
        if (footer && scrollY > 400) {
            const footerRect = footer.getBoundingClientRect();
            const windowHeight = window.innerHeight;
            if (footerRect.top < windowHeight) {
                const overlap = windowHeight - footerRect.top;
                backToTopBtn.style.bottom = `${overlap + 20}px`;
            } else {
                backToTopBtn.style.bottom = '';
            }
        }
    }

    window.addEventListener('scroll', handleScroll, { passive: true });
    handleScroll();

    backToTopBtn.addEventListener('click', (e) => {
        e.preventDefault();
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

/* ==========================================================================
   3. PROJECT FILTER SYSTEM
   ========================================================================== */
function initProjectFilters() {
    const filterButtons = document.querySelectorAll('.filter-btn');
    const projectCards = document.querySelectorAll('.project-card');

    if (!filterButtons.length || !projectCards.length) return;

    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            filterButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const filterValue = btn.getAttribute('data-filter');

            projectCards.forEach(card => {
                const category = card.getAttribute('data-category') || '';

                if (filterValue === 'all' || category.includes(filterValue)) {
                    card.style.display = 'flex';
                    requestAnimationFrame(() => {
                        card.style.opacity = '1';
                        card.style.transform = 'translateY(0)';
                    });
                } else {
                    card.style.opacity = '0';
                    card.style.transform = 'translateY(15px)';
                    setTimeout(() => {
                        card.style.display = 'none';
                    }, 250);
                }
            });
        });
    });
}

/* ==========================================================================
   4. CONTACT FORM AJAX HANDLER
   ========================================================================== */
function initContactForm() {
    const contactForm = document.getElementById('contact-form');
    if (!contactForm) return;

    const alertSuccess = document.getElementById('contact-alert-success');
    const alertError = document.getElementById('contact-alert-error');
    const submitBtn = contactForm.querySelector('button[type="submit"]');

    contactForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (alertSuccess) alertSuccess.style.display = 'none';
        if (alertError) alertError.style.display = 'none';

        const formData = new FormData(contactForm);
        const payload = {
            name: formData.get('name')?.toString().trim(),
            email: formData.get('email')?.toString().trim(),
            subject: formData.get('subject')?.toString().trim(),
            message: formData.get('message')?.toString().trim()
        };

        if (!payload.name || !payload.email || !payload.subject || !payload.message) {
            showError("Please complete all required fields.");
            return;
        }

        const originalBtnHtml = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = `
            <span class="spinner-border spinner-border-sm" role="status" aria-hidden="true" style="margin-right: 8px;"></span>
            Transmitting Message...
        `;

        try {
            const response = await fetch('/api/contact', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (response.ok && data.status === 'success') {
                if (alertSuccess) {
                    alertSuccess.textContent = data.message || "Thank you! Your message has been sent successfully. Janarthanan will reply shortly.";
                    alertSuccess.style.display = 'flex';
                }
                contactForm.reset();
            } else {
                showError(data.error || "Unable to send message. Please reach out directly to janarthanan.dev@gmail.com.");
            }
        } catch (err) {
            showError("Network error. Please verify your connection or email directly.");
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalBtnHtml;
            if (typeof lucide !== 'undefined') lucide.createIcons();
        }
    });

    function showError(message) {
        if (alertError) {
            alertError.textContent = message;
            alertError.style.display = 'flex';
        }
    }
}

/* ==========================================================================
   5. PROJECT DETAILS MODAL HANDLER
   ========================================================================== */
function initProjectModal() {
    const modalElement = document.getElementById('projectDetailsModal');
    if (!modalElement) return;

    const modalTitle = document.getElementById('modalProjectTitle');
    const modalCategory = document.getElementById('modalProjectCategory');
    const modalDescription = document.getElementById('modalProjectDescription');
    const modalDetailed = document.getElementById('modalProjectDetailed');
    const modalTech = document.getElementById('modalProjectTech');
    const modalGithub = document.getElementById('modalProjectGithub');
    const modalLive = document.getElementById('modalProjectLive');

    const detailButtons = document.querySelectorAll('.btn-view-details');
    detailButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const title = btn.getAttribute('data-title');
            const category = btn.getAttribute('data-category');
            const desc = btn.getAttribute('data-desc');
            const detailed = btn.getAttribute('data-detailed');
            const tech = btn.getAttribute('data-tech');
            const github = btn.getAttribute('data-github');
            const live = btn.getAttribute('data-live');

            if (modalTitle) modalTitle.textContent = title;
            if (modalCategory) modalCategory.textContent = category;
            if (modalDescription) modalDescription.textContent = desc;
            if (modalDetailed) modalDetailed.textContent = detailed;

            if (modalTech && tech) {
                modalTech.innerHTML = '';
                tech.split(',').forEach(item => {
                    const span = document.createElement('span');
                    span.className = 'tech-pill';
                    span.textContent = item.trim();
                    modalTech.appendChild(span);
                });
            }

            if (modalGithub) {
                if (github && github !== '#') {
                    modalGithub.href = github;
                    modalGithub.style.display = 'inline-flex';
                } else {
                    modalGithub.style.display = 'none';
                }
            }

            if (modalLive) {
                if (live && live !== '#') {
                    modalLive.href = live;
                    modalLive.style.display = 'inline-flex';
                } else {
                    modalLive.style.display = 'none';
                }
            }

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });
}

/* ==========================================================================
   6. ANIMATED INDIAN STANDARD TIME (IST - ASIA/KOLKATA) CLOCK
   ========================================================================== */
function initIndianClock() {
    const hourHand = document.getElementById('ist-hour-hand');
    const minuteHand = document.getElementById('ist-minute-hand');
    const secondHand = document.getElementById('ist-second-hand');
    const timeDisplay = document.getElementById('ist-digital-time');
    const ampmDisplay = document.getElementById('ist-digital-ampm');
    const dateDisplay = document.getElementById('ist-digital-date');
    const miniClock = document.getElementById('hero-mini-clock');

    if (!timeDisplay && !hourHand) return;

    function getISTDate() {
        const now = new Date();
        // Convert to UTC milliseconds, then offset by +5.5 hours for IST
        const utc = now.getTime() + (now.getTimezoneOffset() * 60000);
        return new Date(utc + (5.5 * 3600000));
    }

    const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

    function updateClock() {
        const ist = getISTDate();

        const hours24 = ist.getHours();
        const hours12 = hours24 % 12 || 12;
        const minutes = ist.getMinutes();
        const seconds = ist.getSeconds();
        const milliseconds = ist.getMilliseconds();
        const ampm = hours24 >= 12 ? 'PM' : 'AM';

        // Analog Hands Angles
        if (secondHand) {
            const secAngle = ((seconds + milliseconds / 1000) / 60) * 360;
            secondHand.style.transform = `rotate(${secAngle}deg)`;
        }
        if (minuteHand) {
            const minAngle = ((minutes + seconds / 60) / 60) * 360;
            minuteHand.style.transform = `rotate(${minAngle}deg)`;
        }
        if (hourHand) {
            const hourAngle = (((hours12 % 12) + minutes / 60) / 12) * 360;
            hourHand.style.transform = `rotate(${hourAngle}deg)`;
        }

        // Digital Display
        if (timeDisplay) {
            const hStr = String(hours12).padStart(2, '0');
            const mStr = String(minutes).padStart(2, '0');
            const sStr = String(seconds).padStart(2, '0');
            timeDisplay.textContent = `${hStr}:${mStr}:${sStr}`;
        }
        if (ampmDisplay) {
            ampmDisplay.textContent = ampm;
        }
        if (dateDisplay) {
            const dayName = days[ist.getDay()];
            const dNum = String(ist.getDate()).padStart(2, '0');
            const mName = months[ist.getMonth()];
            const yNum = ist.getFullYear();
            dateDisplay.textContent = `${dayName}, ${dNum} ${mName} ${yNum}`;
        }
        if (miniClock) {
            const hStr = String(hours12).padStart(2, '0');
            const mStr = String(minutes).padStart(2, '0');
            miniClock.textContent = `${hStr}:${mStr} ${ampm} IST`;
        }

        requestAnimationFrame(updateClock);
    }

    requestAnimationFrame(updateClock);
}

/* ==========================================================================
   7. SKILL CATEGORY FILTERS & INTERACTIVITY
   ========================================================================== */
function initSkillFilters() {
    const filterButtons = document.querySelectorAll('.skill-filter-btn');
    const skillCards = document.querySelectorAll('.skill-card-modern');

    if (!filterButtons.length || !skillCards.length) return;

    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            filterButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const filterValue = btn.getAttribute('data-filter');

            skillCards.forEach(card => {
                const category = card.getAttribute('data-category');
                if (filterValue === 'all' || category === filterValue) {
                    card.style.display = 'block';
                    card.style.opacity = '0';
                    card.style.transform = 'scale(0.95)';
                    setTimeout(() => {
                        card.style.opacity = '1';
                        card.style.transform = 'scale(1)';
                    }, 50);
                } else {
                    card.style.display = 'none';
                }
            });
        });
    });
}

/* ==========================================================================
   8. CERTIFICATE PREVIEW MODAL
   ========================================================================== */
function initCertificateModal() {
    const modalElement = document.getElementById('certificatePreviewModal');
    if (!modalElement) return;

    const modalTitle = document.getElementById('certModalTitle');
    const modalOrg = document.getElementById('certModalOrg');
    const modalDate = document.getElementById('certModalDate');
    const modalDesc = document.getElementById('certModalDesc');
    const imgContainer = document.getElementById('certModalImgWrap');
    const iframeContainer = document.getElementById('certModalIframeWrap');
    const modalImg = document.getElementById('certModalImg');
    const modalIframe = document.getElementById('certModalIframe');
    const downloadBtn = document.getElementById('certModalDownloadBtn');
    const verifyBtn = document.getElementById('certModalVerifyBtn');

    const previewButtons = document.querySelectorAll('.btn-preview-cert');
    previewButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const title = btn.getAttribute('data-title');
            const org = btn.getAttribute('data-org');
            const date = btn.getAttribute('data-date');
            const desc = btn.getAttribute('data-desc');
            const fileUrl = btn.getAttribute('data-file');
            const fileType = btn.getAttribute('data-type') || 'image';
            const verifyUrl = btn.getAttribute('data-verify');

            if (modalTitle) modalTitle.textContent = title;
            if (modalOrg) modalOrg.textContent = org;
            if (modalDate) modalDate.textContent = date ? `Issued: ${date}` : '';
            if (modalDesc) modalDesc.textContent = desc || '';

            if (fileType === 'pdf' || fileUrl.toLowerCase().endsWith('.pdf')) {
                if (imgContainer) imgContainer.style.display = 'none';
                if (iframeContainer) iframeContainer.style.display = 'block';
                if (modalIframe) modalIframe.src = fileUrl;
            } else {
                if (iframeContainer) iframeContainer.style.display = 'none';
                if (imgContainer) imgContainer.style.display = 'block';
                if (modalImg) modalImg.src = fileUrl;
            }

            if (downloadBtn) {
                downloadBtn.href = fileUrl;
                downloadBtn.setAttribute('download', `${title.replace(/\s+/g, '_')}_Certificate`);
            }

            if (verifyBtn) {
                if (verifyUrl && verifyUrl.startsWith('http')) {
                    verifyBtn.href = verifyUrl;
                    verifyBtn.style.display = 'inline-flex';
                } else {
                    verifyBtn.style.display = 'none';
                }
            }

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });

    // Reset iframe on modal close
    modalElement.addEventListener('hidden.bs.modal', () => {
        if (modalIframe) modalIframe.src = '';
        if (modalImg) modalImg.src = '';
    });
}

/* ==========================================================================
   9. SEMESTER MARK SHEET PREVIEW MODAL
   ========================================================================== */
function initMarksheetModal() {
    const modalElement = document.getElementById('marksheetPreviewModal');
    if (!modalElement) return;

    const modalTitle = document.getElementById('marksheetModalTitle');
    const modalYear = document.getElementById('marksheetModalYear');
    const modalGpa = document.getElementById('marksheetModalGpa');
    const modalDetails = document.getElementById('marksheetModalDetails');
    const imgContainer = document.getElementById('marksheetModalImgWrap');
    const iframeContainer = document.getElementById('marksheetModalIframeWrap');
    const modalImg = document.getElementById('marksheetModalImg');
    const modalIframe = document.getElementById('marksheetModalIframe');
    const downloadBtn = document.getElementById('marksheetModalDownloadBtn');

    const previewButtons = document.querySelectorAll('.btn-preview-marksheet');
    previewButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const semNum = btn.getAttribute('data-sem');
            const semName = btn.getAttribute('data-name');
            const year = btn.getAttribute('data-year');
            const cgpa = btn.getAttribute('data-cgpa');
            const gpa = btn.getAttribute('data-gpa');
            const details = btn.getAttribute('data-details');
            const fileUrl = btn.getAttribute('data-file');

            if (modalTitle) modalTitle.textContent = semName || `Semester ${semNum} Result`;
            if (modalYear) modalYear.textContent = year ? `Academic Year: ${year}` : '';
            if (modalGpa) modalGpa.textContent = `CGPA: ${cgpa || 'N/A'} • SGPA: ${gpa || 'N/A'}`;
            if (modalDetails) modalDetails.textContent = details || 'Regular semester examination mark sheet.';

            if (fileUrl && fileUrl.toLowerCase().endsWith('.pdf')) {
                if (imgContainer) imgContainer.style.display = 'none';
                if (iframeContainer) iframeContainer.style.display = 'block';
                if (modalIframe) modalIframe.src = fileUrl;
            } else if (fileUrl) {
                if (iframeContainer) iframeContainer.style.display = 'none';
                if (imgContainer) imgContainer.style.display = 'block';
                if (modalImg) modalImg.src = fileUrl;
            } else {
                if (imgContainer) imgContainer.style.display = 'none';
                if (iframeContainer) iframeContainer.style.display = 'none';
            }

            if (downloadBtn) {
                downloadBtn.href = fileUrl || '#';
                downloadBtn.setAttribute('download', `Janarthanan_Semester_${semNum}_Marksheet`);
            }

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });

    modalElement.addEventListener('hidden.bs.modal', () => {
        if (modalIframe) modalIframe.src = '';
        if (modalImg) modalImg.src = '';
    });
}
