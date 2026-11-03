from pathlib import Path  # 파일과 폴더 경로를 안전하게 다루기 위해 pathlib의 Path를 가져옵니다.
import streamlit as st  # Python 코드로 웹 화면을 만들기 위해 Streamlit을 st라는 별칭으로 가져옵니다.

st.set_page_config(page_title="캐릭터 등록소", page_icon="💕")  # 브라우저 탭 제목과 아이콘처럼 페이지 전체 설정을 먼저 지정합니다.

st.title("나만의 캐릭터 등록소")  # Streamlit 화면의 가장 큰 제목을 표시합니다.
st.info("정보를 입력하고 나를 대표할 캐릭터를 선택해 주세요.🙌")

name = st.text_input("캐릭터 이름을 입력하세요")  # 사용자가 입력한 이름 문자열을 name 변수에 저장합니다.
age = st.number_input("나이를 입력하세요", min_value=0, max_value=120, value=20)  # 계산 결과나 입력값을 이후 코드에서 다시 쓰기 위해 변수에 저장합니다.

# 캐릭터의 성격을 하나 선택합니다.
personality = st.radio(
    "캐릭터의 성격을 선택하세요",
    ["활발함", "차분함", "엉뚱함","똑똑한","귀여운"],
)

# 현재 실행 중인 파이썬 파일의 위치
current_file = Path(__file__).resolve()

# 06_my-streamlit.py에서 세 단계 위로 이동한 후 imgs 폴더를 지정
image_dir = current_file.parent.parent / "imgs"

# imgs 폴더에서 이미지 파일 찾기
imgs_files = sorted(
    list(image_dir.glob("*.png"))
    + list(image_dir.glob("*.jpg"))
    + list(image_dir.glob("*.jpeg"))
)
# 이미지 파일이 없는 경우 안내 메시지를 출력합니다.
if not imgs_files:
    st.warning(f"이미지 파일을 찾을 수 없습니다: {image_dir}")
    st.write("imgs 폴더에 캐릭터 이미지를 넣어 주세요.")

else:
    # 이미지 파일 중에서 대표 캐릭터 하나를 선택합니다.
    selected_image = st.selectbox(
        "대표 캐릭터를 선택하세요",
        imgs_files,
        format_func=lambda image_file: image_file.stem,
    )
 # 선택한 이미지를 즉시 화면에 출력합니다.
    st.image(
        selected_image,
        caption=f"선택한 캐릭터: {selected_image.stem}",
        width=300,
    )

  # 등록 버튼을 누른 경우 최종 결과를 출력합니다.
    if st.button("대표 캐릭터 등록하기"):

        # 이름이 비어 있다면 경고 메시지를 출력합니다.
        if not name.strip():
            st.warning("캐릭터 이름을 입력해 주세요.")

        # 이름이 입력됐다면 최종 등록 결과를 출력합니다.
        else:
            st.success("대표 캐릭터가 등록되었습니다! 🎉")
            st.subheader(f"{name}님의 대표 캐릭터")

            # 최종 등록 영역에도 선택한 이미지를 출력합니다.
            st.image(
                selected_image,
                caption=f"{name}님의 대표 캐릭터",
                width=300,
            )

            # 사용자가 입력하고 선택한 내용을 출력합니다.
            st.write(f"**캐릭터 이름:** {name}")
            st.write(f"**나이:** {age}세")
            st.write(f"**성격:** {personality}")
            st.write(f"**대표 캐릭터:** {selected_image.stem}")