# Phân tích và thiết kế: nút "Hoàn tác"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_song(code, title)` | Hai chuỗi; xóa khoảng trắng hai đầu, mã chuyển thành chữ hoa | `Đã thêm: CODE - Tên` | Mã đã có: `Bài CODE đã có trong danh sách phát.` |
| `remove_song(code)` | Chuỗi mã bài | `Đã bỏ: CODE - Tên` | Không tìm thấy: `Không tìm thấy bài CODE trong danh sách phát.` |
| `undo()` | Không có tham số | Thêm: `Đã hoàn tác thêm: CODE - Tên`; bỏ: `Đã hoàn tác bỏ: CODE - Tên (về vị trí N)` | Rỗng hoặc vượt hết limit: `Không còn thao tác nào để hoàn tác.` |
| `to_lines()` | Không có tham số | List các dòng `1. CODE - Tên` | Rỗng: `["Danh sách phát đang trống."]` |

## 2. Thiết kế nhật ký thao tác

| Câu hỏi thiết kế | Quyết định | Lý do |
|---|---|---|
| Mỗi thao tác ghi những thông tin gì? | Loại `add/remove`, mã, tên và vị trí gốc của thao tác bỏ | Chỉ ghi đúng dữ liệu cần đảo lại |
| Các thao tác nối với nhau thế nào? | Danh sách liên kết đôi; `undo_head` là mới nhất, `undo_tail` là cũ nhất | Push/pop đầu và bỏ tail đều có con trỏ |
| Thao tác mới thêm ở đầu nào, lấy ra ở đầu nào? | Thêm node mới vào `undo_head`; lấy ra từ `undo_head` | Hoàn tác phải lấy thao tác gần nhất |
| Bỏ thao tác cũ nhất khi vượt limit | Khi `undo_count > limit`, gỡ `undo_tail`, cập nhật con trỏ trước của tail | Chỉ giữ đúng các thao tác gần nhất |

Hình nhật ký sau ba thao tác ở bẫy 5:

```text
undo_head (mới nhất)
remove ZM001 | position=1
          prev <-> next
add ZM004 | position=0
          prev <-> next
remove ZM002 | position=2
undo_tail (cũ nhất)
```

Cấu trúc thực tế là: `head -> remove(ZM001) -> add(ZM004) -> remove(ZM002) -> tail`.

## 3. Hai phương án trả bài về chỗ cũ

| | Phương án 1: ghi vị trí | Phương án 2: ghi bài đứng trước |
|---|---|---|
| Thông tin phải ghi | Vị trí một-based tại lúc bỏ | Bài đứng trước (hoặc cờ bài đầu) |
| Cách đưa bài về chỗ cũ | Chèn node tại vị trí đã ghi | Tìm node đứng trước rồi chèn sau nó |
| Chi phí | O(n) để duyệt tới vị trí | O(n) để tìm bài đứng trước |
| Trường hợp dễ sai | Vị trí có thể không còn hợp lệ sau thay đổi rất lớn | Bài đứng trước có thể đã bị xóa trong thao tác khác |

Phương án được chọn: ghi **vị trí**. Với thao tác hoàn tác theo thứ tự ngược, vị trí ghi tại thời điểm thao tác đó đã xảy ra mô tả chính trạng thái cần khôi phục.

Vì sao phương án vẫn đúng khi hoàn tác nhiều thao tác đan xen: bỏ ZM002 vị trí 2, thêm ZM004, bỏ ZM001 vị trí 1. Hoàn tác ZM001 về vị trí 1 trước, hoàn tác thêm ZM004 bằng gỡ ZM004, rồi hoàn tác bỏ ZM002 tại vị trí 2. Mỗi bước đảo ngược đúng trạng thái liền trước thao tác đó.

## 4. Mã giả của undo

```text
nếu undo_head == NULL:
    trả "Không còn thao tác nào để hoàn tác."
operation <- popHead(undo)
nếu operation.kind == "add":
    tìm node operation.code trong danh sách
    nếu tìm thấy: xóa node đó
    pushHead(redo, operation)
    trả "Đã hoàn tác thêm: ..."
nếu operation.kind == "remove":
    chèn operation.code - operation.title
        tại operation.position
    pushHead(redo, operation)
    trả "Đã hoàn tác bỏ: ... (về vị trí position)"
```

## 5. Big-O thời gian

| Việc | Big-O | Lý do |
|---|---|---|
| `add_song` | O(n) | Tìm trùng mã, còn chèn cuối là O(1) |
| `remove_song` | O(n) | Duyệt danh sách để tìm mã |
| `undo` | O(n) | Hoàn tác bỏ chèn vào vị trí/duyệt tới vị trí |
| `to_lines` | O(n) | Duyệt toàn bộ danh sách |
| Ghi một thao tác vào nhật ký | O(1) | Thêm node vào `head` |
| Lấy thao tác gần nhất | O(1) | Lấy và gỡ `undo_head` |
| Bỏ thao tác cũ nhất | O(1) | Có con trỏ `tail` và `tail.prev` |

## Nghiên cứu mở rộng

Stack là cấu trúc LIFO: phần tử được thêm sau cùng (`push`) sẽ được lấy ra đầu tiên (`pop`). Hoàn tác dùng stack vì thao tác gần nhất phải đảo ngược trước. Nhật ký bài này vẫn là stack cho phần undo, nhưng là stack bị giới hạn bằng `limit`, có `tail` để loại thao tác cũ, và có một stack redo thứ hai.

Thiết kế nút "Làm lại": thêm stack redo với thao tác gần nhất ở `redo_head`. Khi undo, chuyển thao tác lấy ra sang redo. Khi redo, lấy thao tác ra, thực hiện lại đúng loại thao tác rồi đưa nó trở lại undo. Một thao tác mới thành công sau undo phải xóa toàn bộ redo; chuỗi làm lại cũ không còn phù hợp với trạng thái mới.

Mã giả của `redo`:

```text
nếu redo_head == NULL:
    trả "Không còn thao tác nào để làm lại."
operation <- popHead(redo)
nếu operation.kind == "add":
    thêm operation.code - operation.title vào cuối danh sách
nếu operation.kind == "remove":
    tìm operation.code trong danh sách
    nếu tìm thấy: xóa node đó
pushHead(undo, operation)
trả thông báo tương ứng
```

Một ứng dụng có hoàn tác và một thao tác không hoàn tác được: trình soạn thảo gõ bỏ chuỗi redo khi người dùng nhập nội dung mới; còn thay đổi đơn giản liên tiếp có thể được gộp thành một thao tác undo theo chính sách ứng dụng.

Nguồn đã đọc:

1. GeeksforGeeks, *Stack Data Structure*, https://www.geeksforgeeks.org/dsa/stack-data-structure/
2. Python Documentation, *Data Structures*, https://docs.python.org/3/tutorial/datastructures.html
