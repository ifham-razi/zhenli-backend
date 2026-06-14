
-- WARNING: This schema is for context only and is not meant to be run.
-- Table order and constraints may not be valid for execution.

CREATE TABLE public.action_plans (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  analysis_id uuid NOT NULL,
  title text NOT NULL,
  description text,
  pkr_amount numeric,
  projected_new_runway_months numeric,
  CONSTRAINT action_plans_pkey PRIMARY KEY (id),
  CONSTRAINT action_plans_analysis_id_fkey FOREIGN KEY (analysis_id) REFERENCES public.analyses(id)
);
CREATE TABLE public.analyses (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  company_id uuid NOT NULL,
  status text NOT NULL DEFAULT 'PENDING'::text,
  health_score integer,
  overall_urgency text,
  error_message text,
  created_at timestamp with time zone NOT NULL DEFAULT timezone('utc'::text, now()),
  CONSTRAINT analyses_pkey PRIMARY KEY (id),
  CONSTRAINT analyses_company_id_fkey FOREIGN KEY (company_id) REFERENCES public.companies(id)
);
CREATE TABLE public.companies (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  user_id uuid NOT NULL,
  name text NOT NULL,
  industry text,
  currency text NOT NULL DEFAULT 'PKR'::text,
  created_at timestamp with time zone NOT NULL DEFAULT timezone('utc'::text, now()),
  CONSTRAINT companies_pkey PRIMARY KEY (id),
  CONSTRAINT companies_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id)
);
CREATE TABLE public.execution_logs (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  analysis_id uuid NOT NULL,
  simulation_type text NOT NULL,
  status text NOT NULL,
  details jsonb,
  timestamp timestamp with time zone NOT NULL DEFAULT timezone('utc'::text, now()),
  CONSTRAINT execution_logs_pkey PRIMARY KEY (id),
  CONSTRAINT execution_logs_analysis_id_fkey FOREIGN KEY (analysis_id) REFERENCES public.analyses(id)
);
CREATE TABLE public.profiles (
  id uuid NOT NULL,
  email text NOT NULL UNIQUE,
  full_name text,
  created_at timestamp with time zone NOT NULL DEFAULT timezone('utc'::text, now()),
  CONSTRAINT profiles_pkey PRIMARY KEY (id),
  CONSTRAINT profiles_id_fkey FOREIGN KEY (id) REFERENCES auth.users(id)
);
CREATE TABLE public.agent_traces (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  analysis_id uuid NOT NULL,
  agent_key text NOT NULL,
  ui_agent_name text NOT NULL,
  step_number integer,
  step_label text,
  reasoning text NOT NULL,
  input_summary text,
  output_summary text,
  payload jsonb DEFAULT '{}'::jsonb,
  created_at timestamp with time zone NOT NULL DEFAULT timezone('utc'::text, now()),
  CONSTRAINT agent_traces_pkey PRIMARY KEY (id),
  CONSTRAINT agent_traces_analysis_id_fkey FOREIGN KEY (analysis_id) REFERENCES public.analyses(id)
);
CREATE TABLE public.agent_iterations (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  analysis_id uuid NOT NULL,
  agent_key text NOT NULL,
  ui_agent_name text NOT NULL,
  iteration_number integer NOT NULL,
  thinking text,
  llm_response text,
  action_type text,
  action_result jsonb,
  created_at timestamp with time zone NOT NULL DEFAULT timezone('utc'::text, now()),
  CONSTRAINT agent_iterations_pkey PRIMARY KEY (id),
  CONSTRAINT agent_iterations_analysis_id_fkey FOREIGN KEY (analysis_id) REFERENCES public.analyses(id)
);
CREATE TABLE public.analysis_outputs (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  analysis_id uuid NOT NULL,
  agent_key text NOT NULL,
  output_json jsonb NOT NULL,
  created_at timestamp with time zone NOT NULL DEFAULT timezone('utc'::text, now()),
  updated_at timestamp with time zone NOT NULL DEFAULT timezone('utc'::text, now()),
  CONSTRAINT analysis_outputs_pkey PRIMARY KEY (id),
  CONSTRAINT analysis_outputs_analysis_id_fkey FOREIGN KEY (analysis_id) REFERENCES public.analyses(id)
);
CREATE TABLE public.signals (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  analysis_id uuid NOT NULL,
  name text NOT NULL,
  severity text NOT NULL,
  value numeric,
  threshold numeric,
  details text,
  CONSTRAINT signals_pkey PRIMARY KEY (id),
  CONSTRAINT signals_analysis_id_fkey FOREIGN KEY (analysis_id) REFERENCES public.analyses(id)
);