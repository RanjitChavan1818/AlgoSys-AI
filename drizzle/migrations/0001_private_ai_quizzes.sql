CREATE TABLE public.ai_quizzes (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), user_id uuid NOT NULL, payload jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now());
GRANT SELECT ON public.ai_quizzes TO authenticated; GRANT ALL ON public.ai_quizzes TO service_role;
ALTER TABLE public.ai_quizzes ENABLE ROW LEVEL SECURITY;
CREATE POLICY quiz_read ON public.ai_quizzes FOR SELECT TO authenticated USING (user_id = auth.uid());