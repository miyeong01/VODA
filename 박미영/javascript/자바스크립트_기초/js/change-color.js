		// 외부 스크립트 파일에는 <script> 태그가 없음.
        let heading = document.querySelector('#heading');
		heading.onclick = function() {
			heading.style.color = "red";
		}
