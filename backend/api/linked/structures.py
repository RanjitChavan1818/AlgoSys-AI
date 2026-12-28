"""Trusted example source. One representation supports all four link layouts."""


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None
        self.prev = None


class Chain:
    def __init__(self, values, double=False, circular=False):
        self.double = double
        self.circular = circular
        self.head = None
        self.tail = None
        self.size = 0
        for value in values:
            self.append(value)

    def close(self):
        if self.tail is not None:
            self.tail.next = self.head if self.circular else None
            if self.double:
                self.head.prev = self.tail if self.circular else None

    def at(self, i):
        if i < 0 or i >= self.size:
            return None
        if self.double and i > self.size // 2:
            p = self.tail
            for _ in range(self.size - 1 - i):
                p = p.prev
            return p
        p = self.head
        for _ in range(i):
            p = p.next
        return p

    def values(self, backward=False):
        if backward and not self.double:
            return self.values()[::-1]
        p = self.tail if backward else self.head
        out = []
        for _ in range(self.size):
            out.append(p.value)
            p = p.prev if backward else p.next
        return out

    def find(self, value):
        p = self.head
        for i in range(self.size):
            if p.value == value:
                return i
            p = p.next
        return -1

    def update(self, i, value):
        p = self.at(i)
        if p is None:
            return False
        p.value = value
        return True

    def insert(self, i, value):
        if i < 0 or i > self.size:
            return False
        left = self.tail if i == self.size else self.at(i - 1)
        right = None if i == self.size else self.head if i == 0 else left.next
        node = Node(value)
        node.next = right
        if self.double:
            node.prev = left
            if right is not None:
                right.prev = node
        if left is None:
            self.head = node
        else:
            left.next = node
        if right is None:
            self.tail = node
        self.size += 1
        self.close()
        return True

    def prepend(self, value):
        return self.insert(0, value)

    def append(self, value):
        return self.insert(self.size, value)

    def before(self, target, value):
        return self.insert(self.find(target), value)

    def after(self, target, value):
        i = self.find(target)
        return i >= 0 and self.insert(i + 1, value)

    def insert_sorted(self, value):
        p = self.head
        i = 0
        while i < self.size and p.value <= value:
            p = p.next
            i += 1
        return self.insert(i, value)

    def remove(self, i):
        if i < 0 or i >= self.size:
            return False
        node = self.at(i)
        left = None if i == 0 else node.prev if self.double else self.at(i - 1)
        right = None if i == self.size - 1 else node.next
        if left is None:
            self.head = right
        else:
            left.next = right
        if right is None:
            self.tail = left
        elif self.double:
            right.prev = left
        node.next = None
        node.prev = None
        self.size -= 1
        self.close()
        return True

    def first_out(self):
        return self.remove(0)

    def last_out(self):
        return self.remove(self.size - 1)

    def erase(self, value, every=False):
        previous = None
        current = self.head
        removed = 0
        for _ in range(self.size):
            following = current.next
            if current.value == value:
                if previous is None:
                    self.head = following
                else:
                    previous.next = following
                if self.double and following is not None:
                    following.prev = previous
                if current is self.tail:
                    self.tail = previous
                self.size -= 1
                current.next = None
                current.prev = None
                removed += 1
                if not every:
                    break
            else:
                previous = current
            current = following
        if self.size == 0:
            self.head = None
            self.tail = None
        self.close()
        return removed

    def unique(self):
        seen = set()
        previous = None
        current = self.head
        for _ in range(self.size):
            following = current.next
            if current.value in seen:
                previous.next = following
                if self.double and following is not None:
                    following.prev = previous
                if current is self.tail:
                    self.tail = previous
                current.next = None
                current.prev = None
                self.size -= 1
            else:
                seen.add(current.value)
                previous = current
            current = following
        self.close()

    def reverse(self):
        previous = None
        current = self.head
        for _ in range(self.size):
            following = current.next
            current.next = previous
            if self.double:
                current.prev = following
            previous = current
            current = following
        self.tail = self.head
        self.head = previous
        self.close()

    def reverse_recursive(self):
        def turn(p, previous, remaining):
            if remaining == 0:
                return previous
            following = p.next
            p.next = previous
            if self.double:
                p.prev = following
            return turn(following, p, remaining - 1)
        self.tail = self.head
        self.head = turn(self.head, None, self.size)
        self.close()

    def clear(self):
        while self.size:
            self.first_out()

    def copy(self):
        return Chain(self.values(), self.double, self.circular)

    def stats(self):
        if self.head is None:
            return (0, None, None, 0)
        p = self.head
        low = high = p.value
        total = 0
        for _ in range(self.size):
            low = min(low, p.value)
            high = max(high, p.value)
            total += p.value
            p = p.next
        return (self.size, low, high, total)
