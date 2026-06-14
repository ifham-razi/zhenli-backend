-- Agent traces, iterations, and full analysis outputs (replaces memory.pkl trace reads)

-- Optional error detail on failed analyses
ALTER TABLE public.analyses
    ADD COLUMN IF NOT EXISTS error_message TEXT;

-- Structured reasoning steps (trace_logger + API trace panel)
CREATE TABLE public.agent_traces (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    analysis_id UUID REFERENCES public.analyses(id) ON DELETE CASCADE NOT NULL,
    agent_key TEXT NOT NULL,
    ui_agent_name TEXT NOT NULL,
    step_number INTEGER,
    step_label TEXT,
    reasoning TEXT NOT NULL,
    input_summary TEXT,
    output_summary TEXT,
    payload JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

CREATE INDEX idx_agent_traces_analysis_id ON public.agent_traces(analysis_id);
CREATE INDEX idx_agent_traces_ui_agent ON public.agent_traces(analysis_id, ui_agent_name);

-- Per-LLM-iteration records (thinking, response, action result)
CREATE TABLE public.agent_iterations (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    analysis_id UUID REFERENCES public.analyses(id) ON DELETE CASCADE NOT NULL,
    agent_key TEXT NOT NULL,
    ui_agent_name TEXT NOT NULL,
    iteration_number INTEGER NOT NULL,
    thinking TEXT,
    llm_response TEXT,
    action_type TEXT,
    action_result JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

CREATE INDEX idx_agent_iterations_analysis_id ON public.agent_iterations(analysis_id);

-- Full JSON output per pipeline stage
CREATE TABLE public.analysis_outputs (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    analysis_id UUID REFERENCES public.analyses(id) ON DELETE CASCADE NOT NULL,
    agent_key TEXT NOT NULL,
    output_json JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    UNIQUE (analysis_id, agent_key)
);

CREATE INDEX idx_analysis_outputs_analysis_id ON public.analysis_outputs(analysis_id);

-- RLS
ALTER TABLE public.agent_traces ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.agent_iterations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.analysis_outputs ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own agent traces"
    ON public.agent_traces FOR SELECT
    USING (EXISTS (
        SELECT 1 FROM public.analyses
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = agent_traces.analysis_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can view own agent iterations"
    ON public.agent_iterations FOR SELECT
    USING (EXISTS (
        SELECT 1 FROM public.analyses
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = agent_iterations.analysis_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can view own analysis outputs"
    ON public.analysis_outputs FOR SELECT
    USING (EXISTS (
        SELECT 1 FROM public.analyses
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = analysis_outputs.analysis_id AND companies.user_id = auth.uid()
    ));

-- Backend service role bypasses RLS; these allow authenticated inserts if needed
CREATE POLICY "Users can insert own agent traces"
    ON public.agent_traces FOR INSERT
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.analyses
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = agent_traces.analysis_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can insert own agent iterations"
    ON public.agent_iterations FOR INSERT
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.analyses
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = agent_iterations.analysis_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can insert own analysis outputs"
    ON public.analysis_outputs FOR INSERT
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.analyses
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = analysis_outputs.analysis_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can update own analysis outputs"
    ON public.analysis_outputs FOR UPDATE
    USING (EXISTS (
        SELECT 1 FROM public.analyses
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = analysis_outputs.analysis_id AND companies.user_id = auth.uid()
    ));
