function validateForm() {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const errorMsg = document.getElementById('errorMsg');

    // 超级管理员直接登录验证
    if (username === 'Admin123' && password === 'Admin123') {
        localStorage.setItem('isLoggedIn', 'true');
        localStorage.setItem('userId', 'admin');
        localStorage.setItem('username', 'Admin123');
        localStorage.setItem('realname', '超级管理员');
        localStorage.setItem('isAdmin', 'true');
        window.location.href = 'index.html';
        return false;
    }

    // 普通用户验证
    // 用户名验证正则表达式
    const usernameRegex = /^[a-zA-Z0-9]+$/;
    
    // 密码验证正则表达式（8-12位，包含大小写字母和数字）
    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d]{8,12}$/;

    if (!usernameRegex.test(username)) {
        errorMsg.textContent = '用户名只能包含字母和数字';
        return false;
    }

    if (!passwordRegex.test(password)) {
        errorMsg.textContent = '密码必须为8-12位，包含大小写字母和数字';
        return false;
    }

    // 发送登录请求到后端验证
    fetch('http://localhost:5000/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            username: username,
            password: password
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // 登录成功，保存用户信息到本地存储
            localStorage.setItem('isLoggedIn', 'true');
            localStorage.setItem('userId', data.user.id);
            localStorage.setItem('username', data.user.username);
            localStorage.setItem('realname', data.user.realname);
            localStorage.setItem('isAdmin', 'false');
            
            // 跳转到首页
            window.location.href = 'index.html';
        } else {
            // 显示错误信息
            errorMsg.textContent = data.message;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        errorMsg.textContent = '登录失败，请稍后重试';
    });

    return false;
} 