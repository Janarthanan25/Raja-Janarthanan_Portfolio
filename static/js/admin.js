/**
 * ADMIN CONTROL PANEL ENGINE - JANARTHANAN DEVELOPER PORTFOLIO
 * Powers admin tab navigation, CRUD modals, live form binding,
 * password visibility toggles, and message viewing.
 */

document.addEventListener('DOMContentLoaded', () => {
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }

    // 1. Tab Navigation & Mobile Sidebar
    initAdminTabs();
    initMobileSidebar();

    // 2. Project Edit Modal Handler
    initProjectEditModals();

    // 3. Skill Edit Modal Handler
    initSkillEditModals();

    // 4. Education Edit Modal Handler
    initEducationEditModals();

    // 5. Internship Edit Modal Handler
    initInternshipEditModals();

    // 6. Certificate Edit Modal Handler
    initCertificateEditModals();

    // 7. Semester Result Edit Modal Handler
    initSemesterResultEditModals();

    // 8. Message Viewer Modal Handler
    initMessageViewModal();

    // 9. Password Visibility Toggles
    initPasswordToggles();

    // 10. Account Settings Client Validation
    initAccountSettingsValidation();

    // 11. Profile & Portfolio Settings Manager
    initProfileSettings();

    // 12. About Highlight Card Editors
    initProfileHighlightEditors();
});

/* ==========================================================================
   1. ADMIN TAB NAVIGATION & MOBILE SIDEBAR
   ========================================================================== */
function initAdminTabs() {
    const tabLinks = document.querySelectorAll('.sidebar-link[data-tab]');
    const tabContents = document.querySelectorAll('.admin-tab-content');

    if (!tabLinks.length || !tabContents.length) return;

    tabLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const targetTabId = link.getAttribute('data-tab');

            tabLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');

            tabContents.forEach(content => {
                if (content.id === targetTabId) {
                    content.style.display = 'block';
                } else {
                    content.style.display = 'none';
                }
            });

            // Update URL hash without jumping
            history.replaceState(null, null, `#${targetTabId.replace('tab-', '')}`);

            if (typeof lucide !== 'undefined') {
                lucide.createIcons();
            }
        });
    });

    // Check URL hash on page load (e.g. #projects, #skills, #settings)
    const hash = window.location.hash.replace('#', '');
    if (hash) {
        const matchingLink = document.querySelector(`.sidebar-link[data-tab="tab-${hash}"]`);
        if (matchingLink) {
            matchingLink.click();
        }
    }
}

function initMobileSidebar() {
    const sidebarToggle = document.getElementById('adminSidebarToggle');
    const sidebar = document.querySelector('.admin-sidebar');
    if (!sidebarToggle || !sidebar) return;

    sidebarToggle.addEventListener('click', () => {
        sidebar.classList.toggle('open');
        document.body.classList.toggle(
            'sidebar-open',
            sidebar.classList.contains('open') && window.innerWidth <= 992
        );
    });

    // Close on link click on small screens
    document.querySelectorAll('.sidebar-link').forEach(link => {
        link.addEventListener('click', () => {
            if (window.innerWidth <= 992) {
                sidebar.classList.remove('open');
                document.body.classList.remove('sidebar-open');
            }
        });
    });
}

/* ==========================================================================
   2. PROJECT EDIT MODAL BINDING
   ========================================================================== */
function initProjectEditModals() {
    const editButtons = document.querySelectorAll('.btn-edit-project');
    const modalElement = document.getElementById('editProjectModal');
    const editForm = document.getElementById('editProjectForm');

    if (!editButtons.length || !modalElement || !editForm) return;

    editButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-id');
            editForm.action = `/admin/projects/edit/${id}`;

            document.getElementById('edit_proj_title').value = btn.getAttribute('data-title') || '';
            document.getElementById('edit_proj_subtitle').value = btn.getAttribute('data-subtitle') || '';
            document.getElementById('edit_proj_desc').value = btn.getAttribute('data-desc') || '';
            document.getElementById('edit_proj_detailed').value = btn.getAttribute('data-detailed') || '';
            document.getElementById('edit_proj_tech').value = btn.getAttribute('data-tech') || '';
            document.getElementById('edit_proj_image').value = btn.getAttribute('data-image') || '';
            document.getElementById('edit_proj_github').value = btn.getAttribute('data-github') || '';
            document.getElementById('edit_proj_live').value = btn.getAttribute('data-live') || '';
            document.getElementById('edit_proj_order').value = btn.getAttribute('data-order') || '0';
            document.getElementById('edit_proj_featured').checked = btn.getAttribute('data-featured') === '1';

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });
}

/* ==========================================================================
   3. SKILL EDIT MODAL BINDING
   ========================================================================== */
function initSkillEditModals() {
    const editButtons = document.querySelectorAll('.btn-edit-skill');
    const modalElement = document.getElementById('editSkillModal');
    const editForm = document.getElementById('editSkillForm');

    if (!editButtons.length || !modalElement || !editForm) return;

    editButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-id');
            editForm.action = `/admin/skills/edit/${id}`;

            document.getElementById('edit_skill_name').value = btn.getAttribute('data-name') || '';
            document.getElementById('edit_skill_cat').value = btn.getAttribute('data-category') || 'Backend';
            document.getElementById('edit_skill_prof').value = btn.getAttribute('data-proficiency') || '80';
            document.getElementById('edit_skill_icon').value = btn.getAttribute('data-icon') || 'code';
            const imgInput = document.getElementById('edit_skill_image');
            if (imgInput) imgInput.value = btn.getAttribute('data-image') || '';
            const docsInput = document.getElementById('edit_skill_docs');
            if (docsInput) docsInput.value = btn.getAttribute('data-docs') || '';
            document.getElementById('edit_skill_order').value = btn.getAttribute('data-order') || '0';

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });
}

/* ==========================================================================
   4. EDUCATION EDIT MODAL BINDING
   ========================================================================== */
function initEducationEditModals() {
    const editButtons = document.querySelectorAll('.btn-edit-education');
    const modalElement = document.getElementById('editEducationModal');
    const editForm = document.getElementById('editEducationForm');

    if (!editButtons.length || !modalElement || !editForm) return;

    editButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-id');
            editForm.action = `/admin/education/edit/${id}`;

            const levelInput = document.getElementById('edit_edu_level');
            if (levelInput) levelInput.value = btn.getAttribute('data-level') || 'college';
            document.getElementById('edit_edu_degree').value = btn.getAttribute('data-degree') || '';
            document.getElementById('edit_edu_inst').value = btn.getAttribute('data-institution') || '';
            document.getElementById('edit_edu_field').value = btn.getAttribute('data-field') || '';
            document.getElementById('edit_edu_grade').value = btn.getAttribute('data-grade') || '';
            document.getElementById('edit_edu_start').value = btn.getAttribute('data-start') || '';
            document.getElementById('edit_edu_end').value = btn.getAttribute('data-end') || '';
            const distInput = document.getElementById('edit_edu_district');
            if (distInput) distInput.value = btn.getAttribute('data-district') || '';
            const locInput = document.getElementById('edit_edu_location');
            if (locInput) locInput.value = btn.getAttribute('data-location') || '';
            const marksInput = document.getElementById('edit_edu_marks');
            if (marksInput) marksInput.value = btn.getAttribute('data-marks') || '';
            const yrInput = document.getElementById('edit_edu_acad_year');
            if (yrInput) yrInput.value = btn.getAttribute('data-acad-year') || '';
            document.getElementById('edit_edu_desc').value = btn.getAttribute('data-desc') || '';

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });
}

/* ==========================================================================
   5. INTERNSHIP EDIT MODAL BINDING
   ========================================================================== */
function initInternshipEditModals() {
    const editButtons = document.querySelectorAll('.btn-edit-internship');
    const modalElement = document.getElementById('editInternshipModal');
    const editForm = document.getElementById('editInternshipForm');

    if (!editButtons.length || !modalElement || !editForm) return;

    editButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-id');
            editForm.action = `/admin/internships/edit/${id}`;

            document.getElementById('edit_intern_company').value = btn.getAttribute('data-company') || '';
            document.getElementById('edit_intern_role').value = btn.getAttribute('data-role') || '';
            document.getElementById('edit_intern_duration').value = btn.getAttribute('data-duration') || '';
            document.getElementById('edit_intern_start').value = btn.getAttribute('data-start') || '';
            document.getElementById('edit_intern_end').value = btn.getAttribute('data-end') || '';
            document.getElementById('edit_intern_desc').value = btn.getAttribute('data-desc') || '';
            document.getElementById('edit_intern_tech').value = btn.getAttribute('data-tech') || '';
            document.getElementById('edit_intern_logo_url').value = btn.getAttribute('data-logo') || '';
            document.getElementById('edit_intern_cert_url').value = btn.getAttribute('data-cert') || '';
            document.getElementById('edit_intern_order').value = btn.getAttribute('data-order') || '0';

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });
}

/* ==========================================================================
   6. CERTIFICATE EDIT MODAL BINDING
   ========================================================================== */
function initCertificateEditModals() {
    const editButtons = document.querySelectorAll('.btn-edit-cert');
    const modalElement = document.getElementById('editCertificateModal');
    const editForm = document.getElementById('editCertificateForm');

    if (!editButtons.length || !modalElement || !editForm) return;

    editButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-id');
            editForm.action = `/admin/certificates/edit/${id}`;

            document.getElementById('edit_cert_title').value = btn.getAttribute('data-title') || '';
            document.getElementById('edit_cert_org').value = btn.getAttribute('data-org') || '';
            document.getElementById('edit_cert_date').value = btn.getAttribute('data-date') || '';
            document.getElementById('edit_cert_desc').value = btn.getAttribute('data-desc') || '';
            document.getElementById('edit_cert_id').value = btn.getAttribute('data-credential') || '';
            document.getElementById('edit_cert_url').value = btn.getAttribute('data-url') || '';
            document.getElementById('edit_cert_file_url').value = btn.getAttribute('data-file') || '';
            document.getElementById('edit_cert_order').value = btn.getAttribute('data-order') || '0';

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });
}

/* ==========================================================================
   7. SEMESTER RESULT EDIT MODAL BINDING
   ========================================================================== */
function initSemesterResultEditModals() {
    const editButtons = document.querySelectorAll('.btn-edit-sem');
    const modalElement = document.getElementById('editSemesterModal');
    const editForm = document.getElementById('editSemesterForm');

    if (!editButtons.length || !modalElement || !editForm) return;

    editButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-id');
            editForm.action = `/admin/semester-results/edit/${id}`;

            document.getElementById('edit_sem_num').value = btn.getAttribute('data-sem') || '3';
            document.getElementById('edit_sem_name').value = btn.getAttribute('data-name') || '';
            document.getElementById('edit_sem_year').value = btn.getAttribute('data-year') || '';
            document.getElementById('edit_sem_gpa').value = btn.getAttribute('data-gpa') || '';
            document.getElementById('edit_sem_cgpa').value = btn.getAttribute('data-cgpa') || '';
            document.getElementById('edit_sem_status').value = btn.getAttribute('data-status') || 'PASS';
            document.getElementById('edit_sem_credits').value = btn.getAttribute('data-credits') || '';
            document.getElementById('edit_sem_details').value = btn.getAttribute('data-details') || '';
            document.getElementById('edit_sem_file_url').value = btn.getAttribute('data-file') || '';

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });
}

/* ==========================================================================
   5. MESSAGE VIEWER MODAL BINDING
   ========================================================================== */
function initMessageViewModal() {
    const viewButtons = document.querySelectorAll('.btn-view-message');
    const modalElement = document.getElementById('viewMessageModal');

    if (!viewButtons.length || !modalElement) return;

    viewButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const sender = btn.getAttribute('data-sender') || '';
            const email = btn.getAttribute('data-email') || '';
            const subject = btn.getAttribute('data-subject') || '';
            const message = btn.getAttribute('data-message') || '';
            const date = btn.getAttribute('data-date') || '';
            const ip = btn.getAttribute('data-ip') || '';

            document.getElementById('modalMsgSender').textContent = sender;
            document.getElementById('modalMsgEmail').textContent = email;
            document.getElementById('modalMsgSubject').textContent = subject;
            document.getElementById('modalMsgBody').textContent = message;
            document.getElementById('modalMsgDate').textContent = `Received: ${date}`;
            document.getElementById('modalMsgIp').textContent = `IP: ${ip}`;
            document.getElementById('modalMsgReplyBtn').href = `mailto:${email}?subject=Re: ${encodeURIComponent(subject)}`;

            if (typeof bootstrap !== 'undefined') {
                const modal = new bootstrap.Modal(modalElement);
                modal.show();
            }
        });
    });
}

/* ==========================================================================
   6. PASSWORD VISIBILITY TOGGLE
   ========================================================================== */
function initPasswordToggles() {
    const toggleButtons = document.querySelectorAll('.password-toggle-btn');

    toggleButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const inputId = btn.getAttribute('data-target');
            const input = document.getElementById(inputId);
            if (!input) return;

            if (input.type === 'password') {
                input.type = 'text';
                btn.innerHTML = '<i data-lucide="eye-off"></i>';
            } else {
                input.type = 'password';
                btn.innerHTML = '<i data-lucide="eye"></i>';
            }

            if (typeof lucide !== 'undefined') {
                lucide.createIcons();
            }
        });
    });
}

/* ==========================================================================
   7. ACCOUNT SETTINGS CLIENT-SIDE VALIDATION
   ========================================================================== */
function initAccountSettingsValidation() {
    const settingsForm = document.getElementById('adminAccountSettingsForm');
    if (!settingsForm) return;

    const currentPassword = document.getElementById('current_password');
    const newPassword = document.getElementById('new_password');
    const confirmPassword = document.getElementById('confirm_password');
    const alertBox = document.getElementById('settings-alert-error');

    settingsForm.addEventListener('submit', (e) => {
        if (alertBox) alertBox.style.display = 'none';

        if (!currentPassword.value.trim()) {
            e.preventDefault();
            showSettingsError("Current password is required to verify changes.");
            currentPassword.focus();
            return;
        }

        if (newPassword.value.trim()) {
            if (newPassword.value.length < 8) {
                e.preventDefault();
                showSettingsError("New password must be at least 8 characters long.");
                newPassword.focus();
                return;
            }

            if (newPassword.value !== confirmPassword.value) {
                e.preventDefault();
                showSettingsError("New password and confirmation password do not match.");
                confirmPassword.focus();
                return;
            }
        }
    });

    function showSettingsError(msg) {
        if (alertBox) {
            alertBox.textContent = msg;
            alertBox.style.display = 'flex';
        }
    }
}

/* ==========================================================================
   8. PROFILE & PORTFOLIO SETTINGS HANDLER
   ========================================================================== */
function initProfileSettings() {
    const btnToggleEdit = document.getElementById('btnToggleEditProfile');
    const btnSaveTop = document.getElementById('btnSaveProfileTop');
    const btnSaveBottom = document.getElementById('btnSaveProfileBottom');
    const btnCancelTop = document.getElementById('btnCancelEditProfileTop');
    const btnCancelBottom = document.getElementById('btnCancelEditProfileBottom');
    const form = document.getElementById('profileSettingsForm');
    const fields = document.querySelectorAll('.profile-field');
    const photoInput = document.getElementById('profilePhotoInput');
    const photoPreview = document.getElementById('profilePhotoPreview');
    const resumeInput = document.getElementById('resumeFileInput');

    if (!form || !btnToggleEdit) return;

    let isEditing = false;
    let initialValues = {};

    function captureInitialValues() {
        fields.forEach(field => {
            if (field.type !== 'file') {
                initialValues[field.name] = field.value;
            }
        });
    }

    captureInitialValues();

    function setEditMode(enable) {
        isEditing = enable;

        fields.forEach(field => {
            if (field.type === 'file') {
                field.disabled = !enable;
            } else {
                field.readOnly = !enable;
            }

            if (enable) {
                field.classList.add('field-editable');
            } else {
                field.classList.remove('field-editable');
            }
        });

        if (enable) {
            btnToggleEdit.style.display = 'none';
            if (btnSaveTop) btnSaveTop.style.display = 'inline-flex';
            if (btnSaveBottom) btnSaveBottom.style.display = 'inline-flex';
            if (btnCancelTop) btnCancelTop.style.display = 'inline-flex';
            if (btnCancelBottom) btnCancelBottom.style.display = 'inline-flex';

            const firstField = document.querySelector('input[name="full_name"]');
            if (firstField) firstField.focus();
        } else {
            btnToggleEdit.style.display = 'inline-flex';
            if (btnSaveTop) btnSaveTop.style.display = 'none';
            if (btnSaveBottom) btnSaveBottom.style.display = 'none';
            if (btnCancelTop) btnCancelTop.style.display = 'none';
            if (btnCancelBottom) btnCancelBottom.style.display = 'none';
        }

        if (typeof lucide !== 'undefined') {
            lucide.createIcons();
        }
    }

    btnToggleEdit.addEventListener('click', () => setEditMode(true));

    const cancelHandler = () => {
        fields.forEach(field => {
            if (field.type !== 'file' && initialValues[field.name] !== undefined) {
                field.value = initialValues[field.name];
            } else if (field.type === 'file') {
                field.value = '';
            }
        });
        setEditMode(false);
    };

    if (btnCancelTop) btnCancelTop.addEventListener('click', cancelHandler);
    if (btnCancelBottom) btnCancelBottom.addEventListener('click', cancelHandler);

    // Live preview for profile photo selection
    if (photoInput && photoPreview) {
        photoInput.addEventListener('change', () => {
            const file = photoInput.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    photoPreview.src = e.target.result;
                };
                reader.readAsDataURL(file);
            }
        });
    }

    // Submit handler with user feedback
    form.addEventListener('submit', () => {
        if (btnSaveTop) {
            btnSaveTop.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Saving...';
            btnSaveTop.disabled = true;
        }
        if (btnSaveBottom) {
            btnSaveBottom.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Saving...';
            btnSaveBottom.disabled = true;
        }
    });
}

function initProfileHighlightEditors() {
    document.querySelectorAll('[data-profile-highlight]').forEach(card => {
        const editButton = card.querySelector('.btn-edit-highlight');
        const editor = card.querySelector('.admin-highlight-editor');
        const titleInput = card.querySelector('.admin-highlight-title-input');
        const descriptionInput = card.querySelector('.admin-highlight-description-input');
        const titlePreview = card.querySelector('.admin-highlight-title');
        const descriptionPreview = card.querySelector('.admin-highlight-description');
        const saveButton = card.querySelector('.btn-save-highlight');
        const cancelButton = card.querySelector('.btn-cancel-highlight');
        const status = card.querySelector('.admin-highlight-status');

        if (!editButton || !editor || !titleInput || !descriptionInput || !titlePreview || !descriptionPreview || !saveButton || !cancelButton || !status) return;

        editButton.addEventListener('click', () => {
            titleInput.value = titlePreview.textContent.trim();
            descriptionInput.value = descriptionPreview.textContent.trim();
            status.textContent = '';
            editor.hidden = false;
            editButton.hidden = true;
            titleInput.focus();
        });

        cancelButton.addEventListener('click', () => {
            editor.hidden = true;
            editButton.hidden = false;
            status.textContent = '';
        });

        saveButton.addEventListener('click', async () => {
            if (!titleInput.reportValidity() || !descriptionInput.reportValidity()) return;

            saveButton.disabled = true;
            status.textContent = 'Saving...';
            status.style.color = '';

            try {
                const response = await fetch(card.dataset.updateUrl, {
                    method: 'POST',
                    credentials: 'same-origin',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        title: titleInput.value,
                        description: descriptionInput.value
                    })
                });
                const result = await response.json();
                if (!response.ok) {
                    throw new Error(result.error || 'Could not save this card.');
                }

                titlePreview.textContent = result.title;
                descriptionPreview.textContent = result.description;
                editor.hidden = true;
                editButton.hidden = false;
                status.textContent = 'Saved.';
                status.style.color = 'var(--admin-success)';
            } catch (error) {
                status.textContent = error.message || 'Could not save this card. Please try again.';
                status.style.color = 'var(--admin-danger)';
            } finally {
                saveButton.disabled = false;
            }
        });
    });
}
