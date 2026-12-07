"""Danh sách phát có nút Hoàn tác: danh sách liên kết đơn cho các bài, và một nhật ký thao tác do bạn tự thiết kế."""

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LogNode:
    """Nút nhật ký liên kết đôi, lưu thao tác và dữ liệu cần hoàn tác."""
    def __init__(self, kind, code, title, position=0, prev=None, next=None):
        self.kind = kind
        self.code = code
        self.title = title
        self.position = position
        self.prev = prev
        self.next = next


class UndoablePlaylist:
    def __init__(self, limit=3):
        self.head = None       # bài đầu danh sách phát
        self.tail = None       # bài cuối danh sách phát
        self.size = 0          # số bài
        self.limit = limit     # số thao tác gần nhất còn hoàn tác được
        self.undo_head = None
        self.undo_tail = None
        self.undo_count = 0
        self.redo_head = None
        if not isinstance(limit, int) or limit < 0:
            self.limit = 0

    def _find_by_code(self, code):
        current = self.head
        position = 1
        while current is not None:
            if getattr(current, "code", current.value.split(" - ", 1)[0]) == code:
                return current, position
            current = current.next
            position += 1
        return None, 0

    def _push_log(self, kind, code, title, position=0):
        node = LogNode(kind, code, title, position)
        node.next = self.undo_head
        if self.undo_head is not None:
            self.undo_head.prev = node
        else:
            self.undo_tail = node
        self.undo_head = node
        self.undo_count += 1
        while self.limit > 0 and self.undo_count > self.limit:
            old = self.undo_tail
            self.undo_tail = old.prev
            if self.undo_tail is not None:
                self.undo_tail.next = None
            else:
                self.undo_head = None
            old.prev = None
            self.undo_count -= 1
        if self.limit == 0:
            self.undo_head = None
            self.undo_tail = None
            self.undo_count = 0

    def _clear_redo(self):
        self.redo_head = None

    def _push_redo(self, kind, code, title, position=0):
        node = LogNode(kind, code, title, position)
        node.next = self.redo_head
        if self.redo_head is not None:
            self.redo_head.prev = node
        self.redo_head = node

    def _pop_redo(self):
        node = self.redo_head
        if node is None:
            return None
        self.redo_head = node.next
        if self.redo_head is not None:
            self.redo_head.prev = None
        node.next = None
        node.prev = None
        return node

    def _add_node_at_tail(self, code, title):
        node = Node(f"{code} - {title}")
        node.code = code
        node.title = title
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def _insert_at(self, code, title, position):
        node = Node(f"{code} - {title}")
        node.code = code
        node.title = title
        if position <= 1 or self.head is None:
            node.next = self.head
            self.head = node
            if self.tail is None:
                self.tail = node
        else:
            previous = self.head
            index = 1
            while previous.next is not None and index < position - 1:
                previous = previous.next
                index += 1
            node.next = previous.next
            previous.next = node
            if node.next is None:
                self.tail = node
        self.size += 1

    def _remove_node(self, node, previous):
        if previous is None:
            self.head = node.next
        else:
            previous.next = node.next
        if node is self.tail:
            self.tail = previous
        node.next = None
        self.size -= 1

    def add_song(self, code, title):
        """Thêm một bài vào cuối danh sách phát. Trả về thông báo (xem đề, mục 2.1)."""
        code = code.strip().upper()
        title = title.strip()
        found, _ = self._find_by_code(code)
        if found is not None:
            return f"Bài {code} đã có trong danh sách phát."

        self._add_node_at_tail(code, title)
        self._push_log("add", code, title)
        self._clear_redo()
        return f"Đã thêm: {code} - {title}"

    def remove_song(self, code):
        """Bỏ bài có mã code. Trả về thông báo (xem đề, mục 2.2)."""
        code = code.strip().upper()
        previous = None
        current = self.head
        position = 1
        while current is not None:
            current_code = getattr(current, "code", current.value.split(" - ", 1)[0])
            if current_code == code:
                title = getattr(current, "title", current.value.split(" - ", 1)[1])
                self._remove_node(current, previous)
                self._push_log("remove", code, title, position)
                self._clear_redo()
                return f"Đã bỏ: {code} - {title}"
            previous = current
            current = current.next
            position += 1
        return f"Không tìm thấy bài {code} trong danh sách phát."

    def undo(self):
        """Hoàn tác thao tác gần nhất còn trong nhật ký. Trả về thông báo (xem đề, mục 2.3)."""
        if self.undo_head is None:
            return "Không còn thao tác nào để hoàn tác."

        operation = self.undo_head
        self.undo_head = operation.next
        if self.undo_head is not None:
            self.undo_head.prev = None
        else:
            self.undo_tail = None
        operation.next = None
        operation.prev = None
        self.undo_count -= 1

        if operation.kind == "add":
            found, position = self._find_by_code(operation.code)
            if found is not None:
                previous = None
                current = self.head
                for _ in range(position - 1):
                    previous = current
                    current = current.next
                self._remove_node(found, previous)
            self._push_redo("add", operation.code, operation.title)
            return f"Đã hoàn tác thêm: {operation.code} - {operation.title}"

        self._insert_at(operation.code, operation.title, operation.position)
        self._push_redo("remove", operation.code, operation.title, operation.position)
        return f"Đã hoàn tác bỏ: {operation.code} - {operation.title} (về vị trí {operation.position})"

    def to_lines(self):
        """Trả về list các dòng hiển thị danh sách phát (xem đề, mục 2.4)."""
        if self.head is None:
            return ["Danh sách phát đang trống."]
        lines = []
        current = self.head
        position = 1
        while current is not None:
            lines.append(f"{position}. {current.value}")
            current = current.next
            position += 1
        return lines

    def redo(self):
        """Làm lại thao tác gần nhất đã được hoàn tác."""
        operation = self._pop_redo()
        if operation is None:
            return "Không còn thao tác nào để làm lại."

        if operation.kind == "add":
            self._add_node_at_tail(operation.code, operation.title)
            self._push_log("add", operation.code, operation.title)
            return f"Đã làm lại thêm: {operation.code} - {operation.title}"

        found, position = self._find_by_code(operation.code)
        if found is not None:
            previous = None
            current = self.head
            for _ in range(position - 1):
                previous = current
                current = current.next
        self._remove_node(found, previous)
        self._push_log("remove", operation.code, operation.title, operation.position)
        return f"Đã làm lại bỏ: {operation.code} - {operation.title}"


if __name__ == "__main__":
    playlist = UndoablePlaylist(limit=3)
    print(playlist.undo())
    print(playlist.add_song("ZM001", "Bình minh trên phố"))
    print(playlist.add_song("  zm002 ", " Mưa đêm "))
    print(playlist.add_song("ZM003", "Đường về nhà"))
    print(playlist.add_song("zm001", "Bình minh trên phố"))
    print(playlist.remove_song("ZM999"))
    print(playlist.remove_song("zm001"))
    print(playlist.undo())
    for line in playlist.to_lines():
        print(line)
    print(playlist.undo())
    print(playlist.add_song("ZM004", "Phố cũ"))
    print(playlist.remove_song("ZM004"))
    print(playlist.undo())
    print(playlist.undo())
    print(playlist.undo())
    print(playlist.undo())
    for line in playlist.to_lines():
        print(line)
    print("Số bài:", playlist.size, "| bài cuối:", playlist.tail.value)
