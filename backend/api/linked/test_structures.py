from unittest import TestCase
from .structures import Chain


class TestLayouts(TestCase):
    def check(self,c,expected):
        self.assertEqual(c.size,len(expected))
        self.assertEqual(c.values(),expected)
        self.assertEqual(c.values(True),expected[::-1])
        p=c.head
        prev=c.tail if c.circular else None
        seen=set()
        for v in expected:
            self.assertNotIn(p,seen)
            seen.add(p)
            self.assertEqual(p.value,v)
            self.assertIs(p.prev,prev if c.double else None)
            prev,p=p,p.next
        self.assertIs(p,c.head if c.circular else None)
        self.assertIs(c.tail,prev)
        if not expected:
            self.assertIsNone(c.head)
            self.assertIsNone(c.tail)

    def test_edges(self):
        for double in (False,True):
            for ring in (False,True):
                for a in [[],[4],[2,-1],[3,3,-1,3,0,0]]:
                    c=Chain(a,double,ring)
                    self.check(c,a)
                    for bad in (-1,len(a)+1):
                        self.assertFalse(c.insert(bad,0))
                        self.assertFalse(c.remove(bad))
                        self.assertFalse(c.update(bad,0))
                    self.assertFalse(c.remove(len(a)))
                    for i in range(len(a)+1):
                        self.assertTrue(c.insert(i,-9))
                        self.check(c,a[:i]+[-9]+a[i:])
                        self.assertTrue(c.remove(i))
                        self.check(c,a)
                    c.reverse()
                    self.check(c,a[::-1])
                    c.reverse_recursive()
                    self.check(c,a)
                    copy=c.copy()
                    for i in range(len(a)):
                        self.assertIsNot(copy.at(i),c.at(i))
                    copy.unique()
                    self.check(copy,list(dict.fromkeys(a)))
                    c.erase(3,True)
                    self.check(c,[v for v in a if v!=3])
                    c.clear()
                    self.check(c,[])

    def test_large_iterative(self):
        for double in (False,True):
            for ring in (False,True):
                a=list(range(10000))
                c=Chain(a,double,ring)
                self.check(c,a)
                c.reverse()
                self.check(c,a[::-1])
                self.assertEqual(c.stats(),(len(a),0,9999,sum(a)))
                c.clear()
                self.check(c,[])

    def test_endpoint_methods(self):
        for double in (False,True):
            for ring in (False,True):
                c=Chain([],double,ring)
                c.append(3)
                c.prepend(1)
                c.before(3,2)
                c.after(3,5)
                c.insert_sorted(4)
                self.check(c,[1,2,3,4,5])
                self.assertFalse(c.before(9,0))
                self.assertFalse(c.after(9,0))
                while c.size:
                    c.last_out()
                self.check(c,[])
