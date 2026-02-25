// 检查登录状态
function checkLoginStatus() {
    const isLoggedIn = localStorage.getItem('isLoggedIn');
    const username = localStorage.getItem('username');
    const userId = localStorage.getItem('userId');
    const isAdmin = localStorage.getItem('isAdmin');

    // 验证所有必要的登录信息是否存在
    if (!isLoggedIn || !username || !userId || isAdmin === null) {
        // 如果缺少任何登录信息，清除所有数据并重定向到登录页面
        localStorage.clear();
        window.location.href = 'login.html';
        return false;
    }
    return true;
}

// 检查是否是管理员
function isAdministrator() {
    return localStorage.getItem('isAdmin') === 'true';
}

// 修改登录函数，连接到后端API
function login(username, password) {
    return fetch('/api/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
        credentials: 'include'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // 登录成功，保存用户信息
            localStorage.setItem('username', data.username);
            return { success: true, username: data.username };
        } else {
            // 登录失败
            return { success: false, message: data.message };
        }
    })
    .catch(error => {
        console.error('登录错误:', error);
        return { success: false, message: '登录请求失败' };
    });
}

// 修改注册函数，连接到后端API
function register(username, password, email) {
    return fetch('/api/register', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password, email }),
        credentials: 'include'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            return { success: true };
        } else {
            return { success: false, message: data.message };
        }
    })
    .catch(error => {
        console.error('注册错误:', error);
        return { success: false, message: '注册请求失败' };
    });
}

// 添加检查登录状态的函数
function checkAuthStatus() {
    return fetch('/api/check-auth', {
        method: 'GET',
        credentials: 'include'
    })
    .then(response => response.json())
    .then(data => {
        if (data.authenticated) {
            localStorage.setItem('username', data.username);
            return { authenticated: true, username: data.username };
        } else {
            localStorage.removeItem('username');
            return { authenticated: false };
        }
    })
    .catch(error => {
        console.error('验证状态错误:', error);
        return { authenticated: false };
    });
}

// 添加退出登录函数
function logout() {
    return fetch('/api/logout', {
        method: 'POST',
        credentials: 'include'
    })
    .then(response => response.json())
    .then(data => {
        localStorage.removeItem('username');
        return { success: true };
    })
    .catch(error => {
        console.error('退出登录错误:', error);
        return { success: false };
    });
}

// 页面加载时检查登录状态
document.addEventListener('DOMContentLoaded', checkLoginStatus);

// 用户数据
const users = [
    // 现有用户...
    { username: "Admin123", password: "Admin123", role: "admin" }
];

// 处理登录表单提交
function handleLogin(event) {
    event.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    // 显示加载状态
    const submitBtn = document.querySelector('button[type="submit"]');
    const originalBtnText = submitBtn.textContent;
    submitBtn.textContent = '登录中...';
    submitBtn.disabled = true;
    
    // 创建表单数据
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    // 调用后端API进行登录验证
    fetch('/api/login', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // 登录成功
            localStorage.setItem('isLoggedIn', 'true');
            localStorage.setItem('currentUser', data.user.username);
            localStorage.setItem('userRole', data.user.role || 'user');
            
            // 根据角色跳转
            if (data.user.username === 'Admin123') {
                window.location.href = 'index.html?admin=true'; // 管理员跳转
            } else {
                window.location.href = 'index.html'; // 普通用户跳转
            }
        } else {
            // 登录失败
            const errorMsg = document.getElementById('errorMsg');
            if (errorMsg) {
                errorMsg.textContent = data.message || '用户名或密码错误';
            } else {
                alert(data.message || '用户名或密码错误');
            }
            submitBtn.textContent = originalBtnText;
            submitBtn.disabled = false;
        }
    })
    .catch(error => {
        console.error('登录错误:', error);
        alert('登录失败，请稍后重试');
        submitBtn.textContent = originalBtnText;
        submitBtn.disabled = false;
    });
}

// 检查是否已经挂载了事件监听器，防止重复添加
function setupLoginForm() {
    const loginForm = document.getElementById('login-form');
    if (loginForm && !loginForm.hasAttribute('data-event-attached')) {
        loginForm.addEventListener('submit', handleLogin);
        loginForm.setAttribute('data-event-attached', 'true');
    }
}

// 页面加载完成后设置表单
document.addEventListener('DOMContentLoaded', setupLoginForm);

// 检查登录状态，用于页面访问控制
function checkLoginStatus() {
    const isLoggedIn = localStorage.getItem('isLoggedIn') === 'true';
    const userRole = localStorage.getItem('userRole');
    
    // 处理需要登录权限的页面
    const restrictedPages = ['soybean_trace.html']; // 添加需要登录才能访问的页面
    const currentPage = window.location.pathname.split('/').pop();
    
    if (restrictedPages.includes(currentPage) && !isLoggedIn) {
        alert('请先登录！');
        window.location.href = 'login.html';
        return false;
    }
    
    // 处理管理员特定功能
    if (currentPage === 'index.html' && isLoggedIn) {
        const urlParams = new URLSearchParams(window.location.search);
        const isAdminView = urlParams.get('admin') === 'true';
        
        if (isAdminView && userRole !== 'admin') {
            // 非管理员试图访问管理页面
            window.location.href = 'index.html';
            return false;
        }
        
        // 显示或隐藏管理员功能
        if (userRole === 'admin') {
            showAdminFeatures();
        }
    }
    
    return true;
}

// 显示管理员功能
function showAdminFeatures() {
    const adminElements = document.querySelectorAll('.admin-only');
    adminElements.forEach(element => {
        element.style.display = 'block';
    });
}

// 退出登录
function logout() {
    localStorage.removeItem('isLoggedIn');
    localStorage.removeItem('currentUser');
    localStorage.removeItem('userRole');
    window.location.href = 'login.html';
}

// 确保页面加载时检查登录状态
document.addEventListener('DOMContentLoaded', checkLoginStatus); 