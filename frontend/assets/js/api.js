const API_BASE_URL = 'http://127.0.0.1:8000/api';

const TokenStore = {
    getAccess() {
        return localStorage.getItem('nth_access_token') || '';
    },
    getRefresh() {
        return localStorage.getItem('nth_refresh_token') || '';
    },
    getUser() {
        try {
            return JSON.parse(localStorage.getItem('nth_current_user') || 'null');
        } catch {
            return null;
        }
    },
    saveSession(user, tokens) {
        if (tokens && tokens.access) {
            localStorage.setItem('nth_access_token', tokens.access);
        }
        if (tokens && tokens.refresh) {
            localStorage.setItem('nth_refresh_token', tokens.refresh);
        }
        if (user) {
            localStorage.setItem('nth_current_user', JSON.stringify(user));
        }
    },
    clearSession() {
        localStorage.removeItem('nth_access_token');
        localStorage.removeItem('nth_refresh_token');
        localStorage.removeItem('nth_current_user');
    }
};

async function apiRequest(endpoint, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...(options.headers || {})
    };

    const token = TokenStore.getAccess();
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers
    });

    if (response.status === 204) {
        return null;
    }

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        if (response.status === 401 && token) {
            TokenStore.clearSession();
        }
        const message = data.detail || 'Đã xảy ra lỗi khi kết nối máy chủ.';
        throw new Error(message);
    }

    return data;
}

const NTH_API = {
    session: TokenStore,

    auth: {
        registerCustomer(payload) {
            return apiRequest('/auth/customer/register/', {
                method: 'POST',
                body: JSON.stringify(payload)
            }).then((res) => {
                TokenStore.saveSession(res.user, res.tokens);
                return res;
            });
        },
        loginCustomer(identifier, password) {
            return apiRequest('/auth/customer/login/', {
                method: 'POST',
                body: JSON.stringify({ identifier, password })
            }).then((res) => {
                TokenStore.saveSession(res.user, res.tokens);
                return res;
            });
        },
        loginStaff(identifier, password) {
            return apiRequest('/auth/staff/login/', {
                method: 'POST',
                body: JSON.stringify({ identifier, password })
            }).then((res) => {
                TokenStore.saveSession(res.user, res.tokens);
                return res;
            });
        },
        loginAdmin(email, password) {
            return apiRequest('/auth/admin/login/', {
                method: 'POST',
                body: JSON.stringify({ email, password })
            }).then((res) => {
                TokenStore.saveSession(res.user, res.tokens);
                return res;
            });
        },
        getProfile() {
            return apiRequest('/auth/me/');
        },
        logout() {
            TokenStore.clearSession();
        },
        getUsers(role = '') {
            const query = role ? `?role=${encodeURIComponent(role)}` : '';
            return apiRequest(`/auth/users/${query}`);
        },
        createStaff(payload) {
            return apiRequest('/auth/users/', {
                method: 'POST',
                body: JSON.stringify(payload)
            });
        },
        updateUser(userId, payload) {
            return apiRequest(`/auth/users/${userId}/`, {
                method: 'PATCH',
                body: JSON.stringify(payload)
            });
        },
        deleteUser(userId) {
            return apiRequest(`/auth/users/${userId}/`, {
                method: 'DELETE'
            });
        }
    },

    catalog: {
        getCategories() {
            return apiRequest('/categories/');
        },
        getProducts(params = {}) {
            const query = new URLSearchParams(params).toString();
            return apiRequest(`/products/${query ? `?${query}` : ''}`);
        },
        getProductDetail(slugOrId) {
            return apiRequest(`/products/${slugOrId}/`);
        },
        createProduct(payload) {
            return apiRequest('/products/', {
                method: 'POST',
                body: JSON.stringify(payload)
            });
        },
        updateProduct(slugOrId, payload) {
            return apiRequest(`/products/${slugOrId}/`, {
                method: 'PATCH',
                body: JSON.stringify(payload)
            });
        },
        deleteProduct(slugOrId) {
            return apiRequest(`/products/${slugOrId}/`, {
                method: 'DELETE'
            });
        },
        getSerials(params = {}) {
            const query = new URLSearchParams(params).toString();
            return apiRequest(`/serials/${query ? `?${query}` : ''}`);
        },
        importSerials(payload) {
            return apiRequest('/serials/', {
                method: 'POST',
                body: JSON.stringify(payload)
            });
        },
        updateSerialStatus(serialId, status) {
            return apiRequest(`/serials/${serialId}/`, {
                method: 'PATCH',
                body: JSON.stringify({ status })
            });
        },
        lookupWarranty(serialNumber) {
            return apiRequest(`/serials/lookup/${encodeURIComponent(serialNumber)}/`);
        }
    },

    orders: {
        getVouchers(includeAll = false) {
            return apiRequest(`/vouchers/${includeAll ? '?all=1' : ''}`);
        },
        applyVoucher(code, subtotal) {
            return apiRequest('/vouchers/apply/', {
                method: 'POST',
                body: JSON.stringify({ code, subtotal })
            });
        },
        getCart() {
            return apiRequest('/cart/');
        },
        addToCart(productId, quantity = 1, variant = 'Chính hãng · Bảo hành 36 tháng') {
            return apiRequest('/cart/items/', {
                method: 'POST',
                body: JSON.stringify({ product_id: productId, quantity, variant })
            });
        },
        updateCartItem(cartItemId, quantity) {
            return apiRequest(`/cart/items/${cartItemId}/`, {
                method: 'PATCH',
                body: JSON.stringify({ quantity })
            });
        },
        removeCartItem(cartItemId) {
            return apiRequest(`/cart/items/${cartItemId}/`, {
                method: 'DELETE'
            });
        },
        syncGuestCart(items) {
            return apiRequest('/cart/sync/', {
                method: 'POST',
                body: JSON.stringify({ items })
            });
        },
        createOrder(payload) {
            return apiRequest('/orders/', {
                method: 'POST',
                body: JSON.stringify(payload)
            });
        },
        getOrders(params = {}) {
            const query = new URLSearchParams(params).toString();
            return apiRequest(`/orders/${query ? `?${query}` : ''}`);
        },
        getOrderDetail(orderCodeOrId) {
            return apiRequest(`/orders/${orderCodeOrId}/`);
        },
        updateOrderStatus(orderCodeOrId, status) {
            return apiRequest(`/orders/${orderCodeOrId}/`, {
                method: 'PATCH',
                body: JSON.stringify({ status })
            });
        },
        lookupOrder(orderCode, phone) {
            const query = new URLSearchParams({ order_code: orderCode, phone }).toString();
            return apiRequest(`/orders/lookup/?${query}`);
        },
        getDashboardStats() {
            return apiRequest('/orders/stats/');
        }
    },

    builder: {
        checkCompatibility(items) {
            return apiRequest('/builds/check-compatibility/', {
                method: 'POST',
                body: JSON.stringify({ items })
            });
        },
        getBuilds(all = false) {
            return apiRequest(`/builds/${all ? '?all=1' : ''}`);
        },
        saveBuild(buildName, items) {
            return apiRequest('/builds/', {
                method: 'POST',
                body: JSON.stringify({ build_name: buildName, items })
            });
        },
        deleteBuild(buildId) {
            return apiRequest(`/builds/${buildId}/`, {
                method: 'DELETE'
            });
        }
    },

    support: {
        getTickets(params = {}) {
            const query = new URLSearchParams(params).toString();
            return apiRequest(`/tickets/${query ? `?${query}` : ''}`);
        },
        createTicket(payload) {
            return apiRequest('/tickets/', {
                method: 'POST',
                body: JSON.stringify(payload)
            });
        },
        updateTicket(ticketCodeOrId, payload) {
            return apiRequest(`/tickets/${ticketCodeOrId}/`, {
                method: 'PATCH',
                body: JSON.stringify(payload)
            });
        },
        lookupTicket(ticketCode, phone) {
            const query = new URLSearchParams({ ticket_code: ticketCode, phone }).toString();
            return apiRequest(`/tickets/lookup/?${query}`);
        },
        getProductReviews(productId) {
            return apiRequest(`/products/${productId}/reviews/`);
        },
        submitReview(productId, rating, comment) {
            return apiRequest(`/products/${productId}/reviews/`, {
                method: 'POST',
                body: JSON.stringify({ rating, comment })
            });
        }
    }
};
window.NTHApi = NTH_API;
window.NTH_API = NTH_API;