CREATE TABLE public.problem_tests (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), problem_id text NOT NULL, ordinal integer NOT NULL, stdin text NOT NULL, expected_output text NOT NULL, hidden boolean NOT NULL DEFAULT true, UNIQUE(problem_id,ordinal));
GRANT ALL ON public.problem_tests TO service_role;
ALTER TABLE public.problem_tests ENABLE ROW LEVEL SECURITY;
CREATE TABLE public.code_submissions (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), user_id uuid NOT NULL, problem_id text NOT NULL, language text NOT NULL, source text NOT NULL, status text NOT NULL, result jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now());
GRANT SELECT ON public.code_submissions TO authenticated; GRANT ALL ON public.code_submissions TO service_role;
ALTER TABLE public.code_submissions ENABLE ROW LEVEL SECURITY;
CREATE POLICY submission_read ON public.code_submissions FOR SELECT TO authenticated USING (user_id = auth.uid());
INSERT INTO public.problem_tests(problem_id,ordinal,stdin,expected_output,hidden) VALUES
('two-sum',1,E'2 7 11 15\n9','[0,1]',false),('two-sum',2,E'3 2 4\n6','[1,2]',false),('two-sum',3,E'3 3\n6','[0,1]',true),('two-sum',4,E'-5 2 8 0\n3','[0,2]',true),('two-sum',5,E'1000000000 -1000000000 7\n0','[0,1]',true),
('max-subarray',1,'-2 1 -3 4 -1 2 1 -5 4','6',false),('max-subarray',2,'-3 -2 -5','-2',true),('max-subarray',3,'0','0',true),('max-subarray',4,'5','5',true),('max-subarray',5,'4 -1 2 1','6',true),
('valid-anagram',1,E'anagram\nnagaram','true',false),('valid-anagram',2,E'rat\ncar','false',false),('valid-anagram',3,E'a\na','true',true),('valid-anagram',4,E'aa\nab','false',true),('valid-anagram',5,E'abc\nab','false',true),
('longest-substring',1,'abcabcbb','3',false),('longest-substring',2,'','0',true),('longest-substring',3,'bbbbb','1',true),('longest-substring',4,'pwwkew','3',true),('longest-substring',5,'abba','2',true),
('binary-search',1,E'-1 0 3 5 9 12\n9','4',false),('binary-search',2,E'1\n1','0',true),('binary-search',3,E'1\n2','-1',true),('binary-search',4,E'-5 0 9\n-5','0',true),('binary-search',5,E'-5 0 9\n9','2',true),
('sort-colors',1,'2 0 2 1 1 0','[0,0,1,1,2,2]',false),('sort-colors',2,'2','[2]',true),('sort-colors',3,'0 0 0','[0,0,0]',true),('sort-colors',4,'2 1 0','[0,1,2]',true),('sort-colors',5,'1 2 1 0','[0,1,1,2]',true),
('reverse-list',1,'1 2 3 4 5','[5,4,3,2,1]',false),('reverse-list',2,'','[]',true),('reverse-list',3,'1','[1]',true),('reverse-list',4,'-1 0 1','[1,0,-1]',true),('reverse-list',5,'2 2','[2,2]',true),
('valid-parentheses',1,'()[]{}','true',false),('valid-parentheses',2,'(]','false',false),('valid-parentheses',3,'([{}])','true',true),('valid-parentheses',4,']','false',true),('valid-parentheses',5,'([)]','false',true),
('merge-k-lists',1,E'1 4 5\n1 3 4\n2 6','[1,1,2,3,4,4,5,6]',false),('merge-k-lists',2,'','[]',true),('merge-k-lists',3,E'\n1','[1]',true),('merge-k-lists',4,E'-5 -1\n-4 0','[-5,-4,-1,0]',true),('merge-k-lists',5,E'2 2\n2','[2,2,2]',true),
('climbing-stairs',1,'3','3',false),('climbing-stairs',2,'1','1',true),('climbing-stairs',3,'2','2',true),('climbing-stairs',4,'10','89',true),('climbing-stairs',5,'45','1836311903',true);