// ==========================================
// GLOBAL STATE & INITIALIZATION
// ==========================================
let appState = {
    user: null,
    rooms: [],
    booking: { room: null, checkIn: null, checkOut: null, totalPrice: 0 }
};

const heroImages = [
    'https://images.unsplash.com/photo-1542314831-c53cd3816002?auto=format&fit=crop&w=1920&q=80',
    'https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=1920&q=80',
    'https://images.unsplash.com/photo-1631049307264-da0ec9d70304?auto=format&fit=crop&w=1920&q=80'
];
let currentHeroIndex = 0;

document.addEventListener('DOMContentLoaded', () => {
    const today = new Date();
    const tomorrow = new Date(today); tomorrow.setDate(tomorrow.getDate() + 1);
    const fmt = (d) => d.toISOString().split('T')[0];

    if (document.getElementById('searchCheckIn')) {
        document.getElementById('searchCheckIn').value = fmt(today);
        document.getElementById('searchCheckOut').value = fmt(tomorrow);
    }

    setInterval(() => {
        const heroBg = document.getElementById('dynamicHeroBg');
        const landingView = document.getElementById('view-landing');
        if (heroBg && landingView && !landingView.classList.contains('d-none')) {
            currentHeroIndex = (currentHeroIndex + 1) % heroImages.length;
            heroBg.style.opacity = 0;
            setTimeout(() => {
                heroBg.style.backgroundImage = `url('${heroImages[currentHeroIndex]}')`;
                heroBg.style.opacity = 1;
            }, 500);
        }
    }, 10000);

    fetchRooms();
});

// ==========================================
// ROUTING & UI HELPERS
// ==========================================
function showView(viewId) {
    document.querySelectorAll('.page-view').forEach(v => v.classList.add('d-none'));
    const target = document.getElementById(viewId);
    if (target) {
        target.classList.remove('d-none');
        window.scrollTo(0, 0);
    }
    const menu = document.getElementById('allPagesMenu');
    if (menu) {
        const bsOffcanvas = bootstrap.Offcanvas.getInstance(menu);
        if (bsOffcanvas) bsOffcanvas.hide();
    }
}

function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    const toast = document.createElement('div');
    const bgClass = type === 'error' ? 'bg-danger' : (type === 'info' ? 'bg-info' : 'bg-navy');
    toast.className = `${bgClass} text-white shadow-lg rounded-3 p-3 mb-3 d-flex align-items-center gap-3`;
    toast.style.animation = 'slideIn 0.3s forwards';
    toast.innerHTML = `<i class="fas ${type === 'error' ? 'fa-exclamation-circle' : 'fa-check-circle'} fa-lg"></i> <span class="fw-medium">${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, 4000);
}

// ==========================================
// AUTHENTICATION (With Admin Redirect)
// ==========================================
function toggleAuth(view) {
    document.getElementById('loginSection').classList.add('d-none');
    document.getElementById('registerSection').classList.add('d-none');
    document.getElementById('forgotSection').classList.add('d-none');
    if (view === 'login') document.getElementById('loginSection').classList.remove('d-none');
    if (view === 'register') document.getElementById('registerSection').classList.remove('d-none');
    if (view === 'forgot') document.getElementById('forgotSection').classList.remove('d-none');
}

async function handleLogin() {
    const email = document.getElementById('loginEmail').value.trim();
    const password = document.getElementById('loginPassword').value;
    const btn = document.getElementById('loginBtn');

    if (!email || !password) return showToast('Please fill in all fields', 'error');

    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Authenticating...';
    btn.disabled = true;

    try {
        const res = await fetch('/api/users/login', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await res.json();

        if (res.ok) {
            // STRICT ADMIN REDIRECT: If admin, send them away from the guest site
            if (email.toLowerCase() === 'mohammed.worktodo@gmail.com') {
                showToast('Welcome back, Admin. Redirecting to Portal...');
                setTimeout(() => {
                    window.location.href = '/admin';
                }, 1000);
                return;
            }

            // Normal Guest Login
            appState.user = { name: data.user.name, email: email, role: 'guest' };
            document.getElementById('dashUserName').innerText = data.user.name;
            showToast(`Welcome back, ${data.user.name}!`);
            showView('view-dashboard');
            fetchRooms();
        } else {
            showToast(data.detail || 'Invalid email or password', 'error');
        }
    } catch (err) {
        showToast('Server error', 'error');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

async function handleRegister() {
    const data = {
        first_name: document.getElementById('regFirst').value.trim(),
        last_name: document.getElementById('regLast').value.trim(),
        email: document.getElementById('regEmail').value.trim(),
        password: document.getElementById('regPassword').value,
        phone: "+254700000000"
    };
    const btn = document.getElementById('regBtn');

    if (!data.first_name || !data.last_name || !data.email || !data.password) return showToast('Fill all fields', 'error');

    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Creating...';
    btn.disabled = true;

    try {
        const res = await fetch('/api/users/register', {
            method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)
        });
        if (res.ok) {
            showToast('Account created! Logging you in...');
            setTimeout(() => {
                document.getElementById('loginEmail').value = data.email;
                document.getElementById('loginPassword').value = data.password;
                toggleAuth('login');
                handleLogin();
            }, 1000);
        } else {
            const err = await res.json();
            showToast(err.detail || 'Registration failed', 'error');
        }
    } catch (err) {
        showToast('Server error', 'error');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

async function handleForgotPassword() {
    const email = document.getElementById('forgotEmail').value.trim();
    const btn = document.getElementById('forgotBtn');

    if (!email || !email.includes('@')) return showToast('Please enter a valid email', 'error');

    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
    btn.disabled = true;

    try {
        const res = await fetch('/api/users/forgot-password', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email })
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            toggleAuth('login');
        } else {
            showToast(data.detail || 'Email not found', 'error');
        }
    } catch (err) {
        showToast('Server error', 'error');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

function handleLogout() {
    appState.user = null;
    showView('view-landing');
    showToast('Logged out successfully', 'info');
}

// ==========================================
// ROOMS & SEARCH
// ==========================================
function handleSearch() {
    const checkIn = document.getElementById('searchCheckIn').value;
    const checkOut = document.getElementById('searchCheckOut').value;
    if (new Date(checkOut) <= new Date(checkIn)) return showToast('Check-out must be after check-in', 'error');

    appState.booking.checkIn = checkIn;
    appState.booking.checkOut = checkOut;
    showView('view-dashboard');
}

async function fetchRooms() {
    const grids = ['landingRoomsGrid', 'dashboardRoomsGrid'];
    grids.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = '<div class="col-12 text-center py-5"><i class="fas fa-spinner fa-spin fa-3x text-gold"></i></div>';
    });

    try {
        const res = await fetch('/api/bookings/all_rooms');
        const data = await res.json();
        appState.rooms = data.rooms;
        renderRooms('landingRoomsGrid');
        renderRooms('dashboardRoomsGrid');
    } catch (err) { showToast('Failed to load rooms', 'error'); }
}

function renderRooms(containerId) {
    const grid = document.getElementById(containerId);
    if (!grid) return;
    grid.innerHTML = '';

    appState.rooms.forEach(room => {
        const imgUrl = `https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=800&q=80`;

        grid.innerHTML += `
            <div class="col-md-6 col-lg-4">
                <div class="room-card h-100 d-flex flex-column">
                    <img src="${imgUrl}" class="room-img" alt="${room.room_type}">
                    <div class="p-4 d-flex flex-column flex-grow-1">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <h5 class="font-serif text-navy mb-0 fw-bold">${room.room_type}</h5>
                            <div class="text-end">
                                <span class="fs-4 fw-bold text-navy">$${room.base_price}</span>
                                <span class="text-muted small">/night</span>
                            </div>
                        </div>
                        <p class="text-muted small mb-4"><i class="fas fa-map-marker-alt text-gold me-2"></i>${room.property_name} - Room ${room.room_number}</p>
                        
                        <div class="mt-auto">
                            <button class="btn btn-gold w-100 fw-bold" onclick="initiateBooking(${room.room_id})">Book Now</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });
}

// ==========================================
// BOOKING & CHECKOUT
// ==========================================
function initiateBooking(roomId) {
    if (!appState.user) {
        showToast('Please login to book this room.', 'info');
        showView('view-auth');
        return;
    }

    const room = appState.rooms.find(r => r.room_id === roomId);
    if (!room) return showToast('Room not found', 'error');

    if (!appState.booking.checkIn) {
        const today = new Date();
        const tomorrow = new Date(today); tomorrow.setDate(tomorrow.getDate() + 1);
        appState.booking.checkIn = today.toISOString().split('T')[0];
        appState.booking.checkOut = tomorrow.toISOString().split('T')[0];
    }

    appState.booking.room = room;
    const d1 = new Date(appState.booking.checkIn);
    const d2 = new Date(appState.booking.checkOut);
    const nights = Math.max(1, Math.ceil((d2 - d1) / (1000 * 60 * 60 * 24)));
    appState.booking.totalPrice = nights * room.base_price;

    document.getElementById('sidebarRoomName').innerText = room.room_type;
    document.getElementById('sidebarProperty').innerText = `${room.property_name} - Room ${room.room_number}`;
    document.getElementById('sidebarCheckIn').innerText = appState.booking.checkIn;
    document.getElementById('sidebarCheckOut').innerText = appState.booking.checkOut;
    document.getElementById('sidebarTotal').innerText = `$${appState.booking.totalPrice.toFixed(2)}`;

    if (appState.user && appState.user.email) {
        document.getElementById('checkoutEmail').value = appState.user.email;
    }

    showView('view-checkout');
    goToStep(1);
}

function goToStep(step) {
    if (step === 2) {
        const fName = document.getElementById('checkoutFirstName').value;
        const lName = document.getElementById('checkoutLastName').value;
        const email = document.getElementById('checkoutEmail').value;
        if (!fName || !lName || !email) {
            return showToast('Please fill in all guest details', 'error');
        }
    }
    document.querySelectorAll('.checkout-step').forEach(el => el.classList.add('d-none'));
    document.getElementById(`checkout-step-${step}`).classList.remove('d-none');
}

function cancelCheckout() {
    showView('view-dashboard');
}

async function processPayment() {
    const btn = document.getElementById('payBtn');
    const originalText = btn.innerHTML;

    const cardName = document.getElementById('payCardName').value;
    if (!cardName) return showToast('Please enter a name (any name will do)', 'error');

    btn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing Simulation...';
    btn.disabled = true;

    try {
        const bookingRes = await fetch('/api/bookings/create', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                email: document.getElementById('checkoutEmail').value,
                property_id: appState.booking.room.property_id,
                room_number: appState.booking.room.room_number,
                check_in: appState.booking.checkIn,
                check_out: appState.booking.checkOut,
                amount: appState.booking.totalPrice
            })
        });

        const bookingData = await bookingRes.json();
        if (!bookingRes.ok) throw new Error(bookingData.detail || 'Booking failed');

        const resId = bookingData.reservation_id || 1;

        await new Promise(resolve => setTimeout(resolve, 1500));

        const payRes = await fetch('/api/bookings/pay', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                reservation_id: resId,
                amount: appState.booking.totalPrice,
                method: 'Card (Simulation)'
            })
        });

        if (!payRes.ok) throw new Error('Payment processing failed');

        const firstName = document.getElementById('checkoutFirstName').value;
        const lastName = document.getElementById('checkoutLastName').value;

        document.getElementById('successGuestName').innerText = `${firstName} ${lastName}`;
        document.getElementById('successRef').innerText = `#HE-${resId.toString().padStart(4, '0')}`;

        new bootstrap.Modal(document.getElementById('successModal')).show();

    } catch (error) {
        showToast(error.message, 'error');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

function finishBooking() {
    bootstrap.Modal.getInstance(document.getElementById('successModal')).hide();
    showTransactions();
}

// ==========================================
// TRANSACTIONS PAGE (Guest)
// ==========================================
function showTransactions() {
    if (!appState.user) {
        showView('view-auth');
        return;
    }
    showView('view-transactions');
    fetchGuestTransactions();
}

async function fetchGuestTransactions() {
    const tbody = document.getElementById('transactionsTableBody');
    tbody.innerHTML = '<tr><td colspan="5" class="text-center py-4"><i class="fas fa-spinner fa-spin fa-2x text-gold"></i></td></tr>';

    try {
        const res = await fetch(`/api/bookings/transactions?email=${appState.user.email}`);
        const data = await res.json();
        tbody.innerHTML = '';

        if (!data.transactions || data.transactions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-4">No transactions found.</td></tr>';
            return;
        }

        data.transactions.forEach(t => {
            const id = t.reservation_id || t.id;
            const room = t.room_number || t.room;
            const amount = t.total_amount || t.amount;

            let statusBadge = `<span class="badge bg-info text-dark">Awaiting Admin Verification</span>`;
            if (t.status === 'Confirmed') statusBadge = `<span class="badge bg-success">Confirmed</span>`;
            if (t.status === 'Cancelled') statusBadge = `<span class="badge bg-danger">Rejected by Admin</span>`;

            tbody.innerHTML += `
                <tr>
                    <td class="fw-bold">#${id}</td>
                    <td>${room}</td>
                    <td>${t.check_in} to ${t.check_out}</td>
                    <td class="fw-bold text-gold">$${amount}</td>
                    <td>${statusBadge}</td>
                </tr>
            `;
        });
    } catch (err) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center text-danger py-4">Error loading transactions.</td></tr>';
    }
}

// ==========================================
// LIVE CHAT SUPPORT
// ==========================================
function toggleChat() {
    const win = document.getElementById('chatWindow');
    win.style.display = win.style.display === 'flex' ? 'none' : 'flex';
}

function handleChatEnter(e) {
    if (e.key === 'Enter') sendChat();
}

function sendChat() {
    const input = document.getElementById('chatInput');
    const msg = input.value.trim();
    if (!msg) return;

    const chatBody = document.getElementById('chatBody');
    chatBody.innerHTML += `<div class="chat-message user-message">${msg}</div>`;
    input.value = '';
    chatBody.scrollTop = chatBody.scrollHeight;

    const typingId = 'typing-' + Date.now();
    chatBody.innerHTML += `<div id="${typingId}" class="chat-message bot-message"><i class="fas fa-ellipsis-h fa-fade"></i></div>`;
    chatBody.scrollTop = chatBody.scrollHeight;

    setTimeout(() => {
        document.getElementById(typingId).remove();
        chatBody.innerHTML += `<div class="chat-message bot-message">Thank you for reaching out! An agent will be with you shortly. For immediate assistance, call 020012876.</div>`;
        chatBody.scrollTop = chatBody.scrollHeight;
    }, 1500);
}