폴더 및 파일명 생성 규칙 (Naming Convention)
**스네이크 표기법(Snake Case)**을 사용하겠습니다.

모두 소문자 (All Lowercase):

Linux(서버)는 대소문자를 구분하기 때문에 소문자를 씁니다. 배포 시 충돌을 막기 위해 무조건 소문자를 씁니다.

❌ ProcessedData, ImageFiles

✅ processed_data, image_files

공백 대신 언더바(_):

공백이 있으면 터미널 명령어를 칠 때 따옴표(" ")로 감싸야 해서 매우 불편합니다.

❌ raw data, temp 1

✅ raw_data, temp_1

특수문자 금지:

한글, 괄호(), &, #, 하이픈(-)등은 절대 쓰지 않습니다. (경로 에러가 일어남)

✅ 오직 영문, 숫자, 언더바(_)만 사용.

순서가 중요할 땐 숫자 접두사:

데이터 처리 순서가 명확해야 한다면 앞에 숫자를 붙여 정렬되게 만듭니다.

✅ 01_raw, 02_processed, 03_features