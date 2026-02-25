document.addEventListener('DOMContentLoaded', function() {
    function setupNewsCarousel(containerId) {
        const container = document.getElementById(containerId);
        const items = container.querySelectorAll('.news-item');
        let currentIndex = 0;

        // 初始化显示状态
        items.forEach((item, index) => {
            item.style.display = index === 0 ? 'block' : 'none';
            item.style.opacity = index === 0 ? '1' : '0';
            // 添加过渡效果
            item.style.transition = 'opacity 1.5s ease-in-out';
        });

        // 切换到下一个新闻
        function showNextNews() {
            const nextIndex = (currentIndex + 1) % items.length;
            
            // 淡出当前新闻
            items[currentIndex].style.opacity = '0';
            setTimeout(() => {
                items[currentIndex].style.display = 'none';
                
                // 显示并淡入下一个新闻
                items[nextIndex].style.display = 'block';
                setTimeout(() => {
                    items[nextIndex].style.opacity = '1';
                }, 100);
                
                currentIndex = nextIndex;
            }, 1500); // 增加过渡时间
        }

        // 设置自动轮播，增加间隔时间到8秒
        return setInterval(showNextNews, 8000);
    }

    // 为两个新闻部分设置轮播
    const fakeNewsInterval = setupNewsCarousel('fakeNews');
    const upgradeNewsInterval = setupNewsCarousel('upgradeNews');

    // 鼠标悬停时暂停轮播
    document.querySelectorAll('.news-carousel').forEach(carousel => {
        carousel.addEventListener('mouseenter', () => {
            clearInterval(fakeNewsInterval);
            clearInterval(upgradeNewsInterval);
        });
        
        carousel.addEventListener('mouseleave', () => {
            // 重新启动轮播
            const carouselId = carousel.id;
            if (carouselId === 'fakeNews') {
                clearInterval(fakeNewsInterval);
                setupNewsCarousel('fakeNews');
            } else if (carouselId === 'upgradeNews') {
                clearInterval(upgradeNewsInterval);
                setupNewsCarousel('upgradeNews');
            }
        });
    });
});