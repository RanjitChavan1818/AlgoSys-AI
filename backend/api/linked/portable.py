"""Small portable demonstrations use local nodes in C and C++ and managed objects in Java."""
EXAMPLES={
"single":("Connect and traverse","NEXT","10 20 30","Link A to B and B to C. Visit A, B and C, then reach null."),
"reverse":("Reverse a chain","REVERSE","30 20 10","Save B, redirect A to null. Save C, redirect B to A. Redirect C to B. Start again at C."),
"double":("Walk backward","BACK","30 20 10","Set B.prev to A and C.prev to B. Start at C and follow B, A and null."),
"ring":("One circular lap","CIRCLE","10 20 30","Close C.next to A. Start at A, visit B and C, then stop on returning to A."),
"both":("Double ring in reverse","BACKCIRCLE","30 20 10","Close both ends. Follow C.prev to B, B.prev to A and A.prev to C. Stop before printing C again."),
"middle":("Find the middle","FAST","20","Start both cursors at A. Slow reaches B as fast reaches C. C has no successor, so return B."),
}


def portable(key):
    title,mode,output,run=EXAMPLES[key]
    programs={}
    for lang in ("Java","C","C++"):
        java=lang=="Java"
        double=mode in ("BACK","BACKCIRCLE")
        ring=mode in ("CIRCLE","BACKCIRCLE")
        lines=[]
        notes=[]
        def add(code,why):
            if java:
                code=code.replace("->",".").replace("NULL","null").replace("Node *","Node ").replace("&a","a").replace("&b","b").replace("&c","c")
            elif lang=="C++":
                code=code.replace("NULL","nullptr")
            lines.append(code)
            notes.append(why)
        add("class Main {" if java else "#include <stdio.h>","Declare the program class." if java else "Import formatted output.")
        add("static class Node {" if java else "typedef struct Node {","Define a node type.")
        add("    int data;","Store one integer payload.")
        add("    Node next;" if java else "    struct Node *next;","Link to the next node.")
        if double:
            add("    Node prev;" if java else "    struct Node *prev;","Retain the predecessor for constant-time backward steps.")
        add("}" if java else "} Node;","Finish the node definition.")
        add("public static void main(String[] args){" if java else "int main(void){","Begin the demonstration.")
        for name,v in zip("abc",(10,20,30)):
            add(f"    Node {name}=new Node(); {name}.data={v};" if java else f"    Node {name}={{{v},NULL"+(",NULL" if double else "")+"};",f"Create {name.upper()} storing {v} with empty links.")
        add("    a.next=&b; b.next=&c;","Build the forward path A to B to C.")
        if double:
            add("    b.prev=&a; c.prev=&b;","Provide the return edges.")
        if ring:
            add("    c.next=&a;","Close the forward cycle.")
            if double:
                add("    a.prev=&c;","Close the backward cycle.")
        add("    Node *head=&a;","Remember the first node.")
        add("    Node *tail=&c;","Remember the final node.")
        if mode=="FAST":
            add("    Node *slow=head;","Start the slow cursor at the head.")
            add("    Node *fast=head;","Start the fast cursor beside it.")
            add("    while(fast!=NULL && fast->next!=NULL){","Require both links before moving fast.")
            add("        slow=slow->next;","Advance one link.")
            add("        fast=fast->next->next;","Advance two links.")
            add("    }","Stop at the end or final node.")
            add('    System.out.println(slow.data);' if java else '    printf("%d",slow->data);',"Print the middle value for this nonempty chain.")
        else:
            add("    Node *p="+("tail;" if double else "head;"),"Choose the starting endpoint.")
            if mode=="REVERSE":
                add("    Node *prev=NULL;","Begin with an empty reversed prefix.")
                add("    while(p!=NULL){","Process each original node.")
                add("        Node *q=p->next;","Save the successor.")
                add("        p->next=prev;","Reverse one edge.")
                add("        prev=p; p=q;","Advance the cursors.")
                add("    }","End the reversal.")
                add("    tail=head; head=prev; p=head;","Exchange the endpoints and reset the output cursor.")
            add("    int count=0;","Count visited nodes for output formatting.")
            add("    do {" if ring else "    while(p!=NULL){","Visit this known nonempty ring once." if ring else "Stop before dereferencing a null pointer.")
            add('        System.out.print((count==0?"":" ")+p.data);' if java else '        printf("%s%d",count==0?"":" ",p->data);',"Print the current payload, separating successive values.")
            add("        count++;","Count this visit.")
            add("        p=p->"+("prev;" if double else "next;"),"Follow the chosen link.")
            add("    } while(p!="+("tail);" if double else "head);") if ring else "    }","Stop at the starting identity." if ring else "Finish traversal.")
        add("}}" if java else "}","End the program. Local native nodes need no heap deallocation.")
        programs[lang]="\n".join(lines)
    return dict(title=title,output=output,run=run,code=programs,notes=notes)
