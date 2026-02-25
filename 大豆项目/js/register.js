function validateAndSubmit(event) {
    event.preventDefault();
    
    // 获取表单数据
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    const realname = document.getElementById('realname').value.trim();
    const organization = document.getElementById('organization').value.trim();
    const genderRadios = document.getElementsByName('gender');
    let gender = null;
    
    for (const radio of genderRadios) {
        if (radio.checked) {
            gender = radio.value;
            break;
        }
    }
    
    // 清除之前的错误消息
    const errorMsg = document.getElementById('errorMsg');
    errorMsg.textContent = '';
    
    // 验证用户名
    if (username.length < 3 || username.length > 20) {
        errorMsg.textContent = '用户名长度应在3-20个字符之间';
        return false;
    }
    
    // 验证密码
    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d]{8,12}$/;
    if (!passwordRegex.test(password)) {
        errorMsg.textContent = '密码必须为8-12位，包含大小写字母和数字';
        return false;
    }
    
    // 验证真实姓名
    if (realname.length < 2) {
        errorMsg.textContent = '请输入有效的真实姓名';
        return false;
    }
    
    // 验证性别
    if (!gender) {
        errorMsg.textContent = '请选择性别';
        return false;
    }
    
    // 表单数据
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    formData.append('realname', realname);
    formData.append('organization', organization);
    formData.append('gender', gender);
    
    // 显示加载状态
    const submitBtn = document.querySelector('button[type="submit"]');
    const originalBtnText = submitBtn.textContent;
    submitBtn.textContent = '注册中...';
    submitBtn.disabled = true;
    
    // 发送请求
    fetch('/api/register', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // 注册成功
            alert('注册成功！即将跳转到登录页面');
            window.location.href = 'login.html';
        } else {
            // 注册失败
            errorMsg.textContent = data.message || '注册失败，请重试';
            submitBtn.textContent = originalBtnText;
            submitBtn.disabled = false;
        }
    })
    .catch(error => {
        console.error('注册错误:', error);
        errorMsg.textContent = '服务器错误，请稍后重试';
        submitBtn.textContent = originalBtnText;
        submitBtn.disabled = false;
    });
    
    return false;
}

// 密码强度提示
document.getElementById('password').addEventListener('input', function() {
    const password = this.value;
    const hasLower = /[a-z]/.test(password);
    const hasUpper = /[A-Z]/.test(password);
    const hasDigit = /\d/.test(password);
    const hasValidLength = password.length >= 8 && password.length <= 12;
    
    let strengthText = '';
    let strengthClass = '';
    
    if (password.length === 0) {
        strengthText = '';
    } else if (hasLower && hasUpper && hasDigit && hasValidLength) {
        strengthText = '密码强度: 强';
        strengthClass = 'strong';
    } else if ((hasLower || hasUpper) && hasDigit && hasValidLength) {
        strengthText = '密码强度: 中';
        strengthClass = 'medium';
    } else {
        strengthText = '密码强度: 弱';
        strengthClass = 'weak';
    }
    
    const strengthIndicator = document.getElementById('strengthIndicator') || document.createElement('div');
    strengthIndicator.id = 'strengthIndicator';
    strengthIndicator.textContent = strengthText;
    strengthIndicator.className = strengthClass;
    
    if (!document.getElementById('strengthIndicator')) {
        this.parentNode.appendChild(strengthIndicator);
    }
}); 