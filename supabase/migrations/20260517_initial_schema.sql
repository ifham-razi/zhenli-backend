-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Profiles Table (extends auth.users)
CREATE TABLE public.profiles (
    id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- Enable RLS for profiles
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own profile" 
    ON public.profiles FOR SELECT 
    USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" 
    ON public.profiles FOR UPDATE 
    USING (auth.uid() = id);

-- Function to handle new user signup
CREATE OR REPLACE FUNCTION public.handle_new_user() 
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, email, full_name)
    VALUES (new.id, new.email, new.raw_user_meta_data->>'full_name');
    RETURN new;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger to automatically create profile on signup
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE PROCEDURE public.handle_new_user();

-- 2. Companies Table
CREATE TABLE public.companies (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE NOT NULL,
    name TEXT NOT NULL,
    industry TEXT,
    city TEXT,
    whatsapp_number TEXT,
    currency TEXT DEFAULT 'PKR' NOT NULL,
    integrations JSONB DEFAULT '{}'::jsonb,
    permitted_actions JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

ALTER TABLE public.companies ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own companies" 
    ON public.companies FOR SELECT 
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own companies" 
    ON public.companies FOR INSERT 
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own companies" 
    ON public.companies FOR UPDATE 
    USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own companies" 
    ON public.companies FOR DELETE 
    USING (auth.uid() = user_id);

-- 3. Analyses Table
CREATE TABLE public.analyses (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    company_id UUID REFERENCES public.companies(id) ON DELETE CASCADE NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING',
    health_score INTEGER,
    overall_urgency TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

ALTER TABLE public.analyses ENABLE ROW LEVEL SECURITY;

-- Note: user_id is not directly on analyses, so we join companies for RLS
CREATE POLICY "Users can view own analyses" 
    ON public.analyses FOR SELECT 
    USING (EXISTS (
        SELECT 1 FROM public.companies 
        WHERE companies.id = analyses.company_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can insert own analyses" 
    ON public.analyses FOR INSERT 
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.companies 
        WHERE companies.id = analyses.company_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can update own analyses" 
    ON public.analyses FOR UPDATE 
    USING (EXISTS (
        SELECT 1 FROM public.companies 
        WHERE companies.id = analyses.company_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can delete own analyses" 
    ON public.analyses FOR DELETE 
    USING (EXISTS (
        SELECT 1 FROM public.companies 
        WHERE companies.id = analyses.company_id AND companies.user_id = auth.uid()
    ));

-- 4. Signals Table
CREATE TABLE public.signals (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    analysis_id UUID REFERENCES public.analyses(id) ON DELETE CASCADE NOT NULL,
    name TEXT NOT NULL,
    severity TEXT NOT NULL,
    value NUMERIC,
    threshold NUMERIC,
    details TEXT
);

ALTER TABLE public.signals ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own signals" 
    ON public.signals FOR SELECT 
    USING (EXISTS (
        SELECT 1 FROM public.analyses 
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = signals.analysis_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can insert own signals" 
    ON public.signals FOR INSERT 
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.analyses 
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = signals.analysis_id AND companies.user_id = auth.uid()
    ));

-- 5. Action Plans Table
CREATE TABLE public.action_plans (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    analysis_id UUID REFERENCES public.analyses(id) ON DELETE CASCADE NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    pkr_amount NUMERIC,
    projected_new_runway_months NUMERIC
);

ALTER TABLE public.action_plans ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own action plans" 
    ON public.action_plans FOR SELECT 
    USING (EXISTS (
        SELECT 1 FROM public.analyses 
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = action_plans.analysis_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can insert own action plans" 
    ON public.action_plans FOR INSERT 
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.analyses 
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = action_plans.analysis_id AND companies.user_id = auth.uid()
    ));

-- 6. Execution Logs Table
CREATE TABLE public.execution_logs (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    analysis_id UUID REFERENCES public.analyses(id) ON DELETE CASCADE NOT NULL,
    simulation_type TEXT NOT NULL,
    status TEXT NOT NULL,
    details JSONB,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

ALTER TABLE public.execution_logs ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own execution logs" 
    ON public.execution_logs FOR SELECT 
    USING (EXISTS (
        SELECT 1 FROM public.analyses 
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = execution_logs.analysis_id AND companies.user_id = auth.uid()
    ));

CREATE POLICY "Users can insert own execution logs" 
    ON public.execution_logs FOR INSERT 
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.analyses 
        JOIN public.companies ON analyses.company_id = companies.id
        WHERE analyses.id = execution_logs.analysis_id AND companies.user_id = auth.uid()
    ));
