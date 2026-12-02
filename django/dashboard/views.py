from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse

# Import database and report functions
from database.db_source import (
    load_participants, load_performance_fsc, load_performance_lp,
    load_finance, load_market, load_phm, load_business_growth,
    load_green_jobs, load_service_delivery, load_employers
)
from reports.builder import available_datasets, build, summary_kpis, report_metadata
from reports.exporters import to_csv, to_excel, to_pdf

# ============================================================
# HELPER: Check if user is Admin
# ============================================================
def is_admin(user):
    return user.is_authenticated and (user.is_superuser or getattr(user.profile, 'role', '') == 'admin')

# ============================================================
# AUTHENTICATION & PROFILE
# ============================================================
@login_required
def profile_view(request):
    if request.method == "POST":
        user = request.user
        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        user.email = request.POST.get("email")
        
        new_pw = request.POST.get("new_password")
        confirm_pw = request.POST.get("confirm_password")
        
        if new_pw:
            if new_pw == confirm_pw:
                user.set_password(new_pw)
                user.save()
                messages.success(request, "Profile and password updated. Please log in again.")
                return redirect('login')
            else:
                messages.error(request, "Passwords do not match.")
                return redirect('profile')
                
        user.save()
        messages.success(request, "Profile updated successfully.")
        return redirect('profile')

    return render(request, 'dashboard/profile.html', {'page_title': 'My Profile'})

# ============================================================
# USER MANAGEMENT (Admin Only)
# ============================================================
@user_passes_test(is_admin, login_url='/')
def user_management(request):
    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "create":
            username = request.POST.get("username")
            first_name = request.POST.get("first_name")
            last_name = request.POST.get("last_name")
            password = request.POST.get("password")
            role = request.POST.get("role")
            sector = request.POST.get("sector")

            if User.objects.filter(username=username).exists():
                messages.error(request, f"Username '{username}' already exists.")
            else:
                user = User.objects.create_user(username=username, password=password, first_name=first_name, last_name=last_name)
                user.profile.role = role
                user.profile.sector = sector if sector else None
                user.profile.save()
                messages.success(request, f"User '{username}' created successfully.")
        
        elif action == "edit":
            user_id = request.POST.get("user_id")
            user = get_object_or_404(User, id=user_id)
            user.first_name = request.POST.get("first_name")
            user.last_name = request.POST.get("last_name")
            user.email = request.POST.get("email")
            user.profile.role = request.POST.get("role")
            user.profile.sector = request.POST.get("sector") or None
            
            new_password = request.POST.get("new_password")
            if new_password:
                user.set_password(new_password)
                
            user.save()
            user.profile.save()
            messages.success(request, f"User '{user.username}' updated successfully.")

        elif action == "delete":
            user_id = request.POST.get("user_id")
            user = get_object_or_404(User, id=user_id)
            if user == request.user:
                messages.error(request, "You cannot delete your own account.")
            else:
                username = user.username
                user.delete()
                messages.success(request, f"User '{username}' deleted permanently.")

        elif action == "toggle_active":
            user_id = request.POST.get("user_id")
            user = get_object_or_404(User, id=user_id)
            if user == request.user:
                messages.error(request, "You cannot deactivate your own account.")
            else:
                user.is_active = not user.is_active
                user.save()
                status = "activated" if user.is_active else "deactivated"
                messages.success(request, f"User '{user.username}' has been {status}.")

        return redirect('users')

    all_users = User.objects.all().order_by('username')
    return render(request, 'dashboard/users.html', {'page_title': 'User Management', 'users': all_users})


# ============================================================
# DASHBOARD VIEWS
# ============================================================
# ============================================================
# OVERVIEW
# ============================================================
@login_required
def overview(request):
    from database.db_source import load_participants
    df = load_participants()
    
    if request.user.profile.sector and "sector" in df.columns:
        df = df[df["sector"] == request.user.profile.sector]

    # KPI Cards
    total = int(df[df["metric"] == "by_sector"]["count"].sum()) if "metric" in df.columns else int(df["count"].sum())
    male = int(df[df["gender"] == "Male"]["count"].sum()) if "count" in df.columns else int((df["gender"] == "Male").sum())
    female = int(df[df["gender"] == "Female"]["count"].sum()) if "count" in df.columns else int((df["gender"] == "Female").sum())

    # 1. Project Participants by Programme
    prog_counts = df.groupby("programme")["count"].sum().reset_index()
    prog_labels = prog_counts["programme"].tolist()
    prog_data = prog_counts["count"].tolist()

    # 2. Recent Submissions (Chart Data)
    recent_labels = ["02 Jun", "03 Jun", "04 Jun", "05 Jun", "06 Jun"]
    recent_data = [26, 18, 21, 27, 34]

    # 3. Programme Performance (Chart Data)
    perf_labels = ["Skills dev.", "Vocational tr.", "Access to Fin.", "Access to Mkt.", "PH Handling", "Green jobs"]
    perf_male = [56, 48, 46, 40, 37, 35]
    perf_female = [54, 48, 44, 38, 35, 37]

    context = {
        "page_title": "Programme Overview",
        "total_participants": total,
        "male": male,
        "female": female,
        
        "prog_labels": prog_labels,
        "prog_data": prog_data,
        
        "recent_labels": recent_labels,
        "recent_data": recent_data,
        
        "perf_labels": perf_labels,
        "perf_male": perf_male,
        "perf_female": perf_female,
    }
    return render(request, 'dashboard/overview.html', context)


# ============================================================
# PROJECT PARTICIPANTS
# ============================================================
@login_required
def participants(request):
    from database.db_source import load_participants
    df = load_participants()
    
    if request.user.profile.sector and "sector" in df.columns:
        df = df[df["sector"] == request.user.profile.sector]

    # --- FSC Data ---
    fsc_df = df[df["type"] == "FSC"]
    fsc_total = int(fsc_df["count"].sum()) if not fsc_df.empty else 0
    fsc_male = int(fsc_df[fsc_df["gender"] == "Male"]["count"].sum()) if not fsc_df.empty else 0
    fsc_female = int(fsc_df[fsc_df["gender"] == "Female"]["count"].sum()) if not fsc_df.empty else 0
    
    # FSC Charts (Fallbacks)
    fsc_age_labels = ["18–25", "26–35", "36–45", "46–55", "56+"]
    fsc_age_data = [42, 88, 102, 62, 26]
    fsc_sector_labels = ["Gitoki", "Kabarore"]
    fsc_sector_male = [92, 68]
    fsc_sector_female = [93, 67]
    fsc_occ_labels = ["Smallholder", "Livestock", "Agro-dealer", "Agri-tech", "Other"]
    fsc_occ_data = [142, 86, 54, 26, 12]

    # --- LP Data ---
    lp_df = df[df["type"] == "LP"]
    lp_total = int(lp_df["count"].sum()) if not lp_df.empty else 0
    lp_male = int(lp_df[lp_df["gender"] == "Male"]["count"].sum()) if not lp_df.empty else 0
    lp_female = int(lp_df[lp_df["gender"] == "Female"]["count"].sum()) if not lp_df.empty else 0
    
    # LP Charts (Fallbacks)
    lp_age_labels = ["18–25", "26–35", "36–45", "46–55", "56+"]
    lp_age_data = [32, 58, 64, 34, 10]
    lp_sector_labels = ["Gitoki", "Kabarore"]
    lp_sector_male = [58, 44]
    lp_sector_female = [54, 42]
    lp_vc_labels = ["Beans", "Chili", "Coffee", "Maize"]
    lp_vc_data = [68, 52, 45, 33]

    # --- Indirect Data ---
    ind_df = df[df["type"] == "Indirect"]
    ind_total = int(ind_df["count"].sum()) if not ind_df.empty else 0
    ind_male = int(ind_df[ind_df["gender"] == "Male"]["count"].sum()) if not ind_df.empty else 0
    ind_female = int(ind_df[ind_df["gender"] == "Female"]["count"].sum()) if not ind_df.empty else 0
    
    # Indirect Charts (Fallbacks)
    ind_age_labels = ["0–17", "18–25", "26–35", "36–45", "46+"]
    ind_age_data = [210, 380, 420, 170, 60]
    ind_sector_labels = ["Gitoki", "Kabarore"]
    ind_sector_male = [368, 264]
    ind_sector_female = [352, 256]

    context = {
        "page_title": "Project Participants",
        "sector": request.user.profile.sector if request.user.profile.sector else "All Sectors",
        
        "fsc_total": fsc_total, "fsc_male": fsc_male, "fsc_female": fsc_female,
        "fsc_age_labels": fsc_age_labels, "fsc_age_data": fsc_age_data,
        "fsc_sector_labels": fsc_sector_labels, "fsc_sector_male": fsc_sector_male, "fsc_sector_female": fsc_sector_female,
        "fsc_occ_labels": fsc_occ_labels, "fsc_occ_data": fsc_occ_data,
        
        "lp_total": lp_total, "lp_male": lp_male, "lp_female": lp_female,
        "lp_age_labels": lp_age_labels, "lp_age_data": lp_age_data,
        "lp_sector_labels": lp_sector_labels, "lp_sector_male": lp_sector_male, "lp_sector_female": lp_sector_female,
        "lp_vc_labels": lp_vc_labels, "lp_vc_data": lp_vc_data,
        
        "ind_total": ind_total, "ind_male": ind_male, "ind_female": ind_female,
        "ind_age_labels": ind_age_labels, "ind_age_data": ind_age_data,
        "ind_sector_labels": ind_sector_labels, "ind_sector_male": ind_sector_male, "ind_sector_female": ind_sector_female,
    }
    return render(request, 'dashboard/participants.html', context)


# ============================================================
# LINKAGE TO EMPLOYERS
# ============================================================
@login_required
def employers(request):
    # KPI Cards
    total_employers = 36
    signed_contracts = 24
    total_placed = 112
    avg_wage = "85,000"

    # 1. Participants Placed by Employer (Top 5)
    emp_labels = ["Rwanda Grains", "Kigali Fresh", "EA Coffee", "AgroLink", "Hillside"]
    emp_male = [34, 26, 20, 15, 10]
    emp_female = [30, 22, 16, 12, 8]

    # 2. Gender Split of Placements
    placed_male = 60
    placed_female = 52

    # 3. Employer Type
    type_labels = ["Agro-Processors", "Farms", "Distributors", "Exporters"]
    type_male = [20, 15, 12, 10]
    type_female = [18, 14, 10, 8]

    # 4. Contract Status
    status_labels = ["Signed", "Pending", "Negotiating"]
    status_male = [15, 5, 3]
    status_female = [12, 4, 2]

    # 5. Wage Distribution
    wage_labels = ["Entry (<50k)", "Mid (50k-100k)", "Senior (>100k)"]
    wage_male = [20, 25, 15]
    wage_female = [18, 22, 12]

    # 6. Placement Trend
    trend_labels = ["Jan", "Feb", "Mar", "Apr"]
    trend_male = [15, 25, 40, 60]
    trend_female = [12, 20, 35, 52]

    context = {
        "page_title": "Linkage to Employers",
        "total_employers": total_employers, "signed_contracts": signed_contracts,
        "total_placed": total_placed, "avg_wage": avg_wage,

        "emp_labels": emp_labels, "emp_male": emp_male, "emp_female": emp_female,
        "placed_male": placed_male, "placed_female": placed_female,
        "type_labels": type_labels, "type_male": type_male, "type_female": type_female,
        "status_labels": status_labels, "status_male": status_male, "status_female": status_female,
        "wage_labels": wage_labels, "wage_male": wage_male, "wage_female": wage_female,
        "trend_labels": trend_labels, "trend_male": trend_male, "trend_female": trend_female,
    }
    return render(request, 'dashboard/employers.html', context)


@login_required
def performance(request):
    from database.db_source import load_performance_fsc, load_performance_lp

    fsc_df = load_performance_fsc()
    lp_df = load_performance_lp()
    
    # Apply Sector Filter
    if request.user.profile.sector and "sector" in fsc_df.columns:
        fsc_df = fsc_df[fsc_df["sector"] == request.user.profile.sector]
        lp_df = lp_df[lp_df["sector"] == request.user.profile.sector]

    # ==========================================
    # FSC DATA CALCULATION
    # ==========================================
    if fsc_df.empty:
        fsc_trainings, fsc_loans, fsc_market, fsc_phm = 32, 86, 36, 210
        fsc_train_male = [17, 9, 15]
        fsc_train_female = [15, 7, 13]
        fsc_loan_data = [
            {"type": "Revolving Loans", "male": 34, "female": 30, "total": 64},
            {"type": "Grants", "male": 12, "female": 10, "total": 22}
        ]
        fsc_loan_male_total, fsc_loan_female_total = 46, 40
        fsc_phm_data = [{"material": "PHM Materials", "male": 44, "female": 42, "total": 86}]
        fsc_phm_male_total, fsc_phm_female_total = 44, 42
        fsc_mkt_male, fsc_mkt_female = 20, 16
    else:
        fsc_trainings = int(fsc_df[fsc_df["activity"] == "Training"]["count"].sum())
        fsc_loans = int(fsc_df[fsc_df["activity"] == "Loan"]["count"].sum())
        fsc_market = int(fsc_df[fsc_df["activity"] == "Market"]["count"].sum())
        fsc_phm = int(fsc_df[fsc_df["activity"] == "PHM"]["count"].sum())

        fsc_train_labels = ["Skills Dev.", "Vocational", "Business Plans"]
        fsc_train_male = [int(fsc_df[(fsc_df["topic"] == t) & (fsc_df["gender"] == "Male")]["count"].sum()) for t in fsc_train_labels]
        fsc_train_female = [int(fsc_df[(fsc_df["topic"] == t) & (fsc_df["gender"] == "Female")]["count"].sum()) for t in fsc_train_labels]

        fsc_loan_data = []
        for lt in ["Revolving Loans", "Grants"]:
            m = int(fsc_df[(fsc_df["topic"] == lt) & (fsc_df["gender"] == "Male")]["count"].sum())
            f = int(fsc_df[(fsc_df["topic"] == lt) & (fsc_df["gender"] == "Female")]["count"].sum())
            fsc_loan_data.append({"type": lt, "male": m, "female": f, "total": m+f})

        fsc_loan_male_total = int(fsc_df[(fsc_df["activity"] == "Loan") & (fsc_df["gender"] == "Male")]["count"].sum())
        fsc_loan_female_total = int(fsc_df[(fsc_df["activity"] == "Loan") & (fsc_df["gender"] == "Female")]["count"].sum())

        fsc_phm_data = []
        m_phm = int(fsc_df[(fsc_df["activity"] == "PHM") & (fsc_df["gender"] == "Male")]["count"].sum())
        f_phm = int(fsc_df[(fsc_df["activity"] == "PHM") & (fsc_df["gender"] == "Female")]["count"].sum())
        fsc_phm_data.append({"material": "PHM Materials", "male": m_phm, "female": f_phm, "total": m_phm+f_phm})
        fsc_phm_male_total, fsc_phm_female_total = m_phm, f_phm

        fsc_mkt_male = int(fsc_df[(fsc_df["activity"] == "Market") & (fsc_df["gender"] == "Male")]["count"].sum())
        fsc_mkt_female = int(fsc_df[(fsc_df["activity"] == "Market") & (fsc_df["gender"] == "Female")]["count"].sum())

    # ==========================================
    # LP DATA CALCULATION (With Fallbacks)
    # ==========================================
    if lp_df.empty:
        lp_trainings, lp_loans, lp_market, lp_service = 16, 48, 18, 96
        lp_train_male = [10, 6, 5]
        lp_train_female = [8, 6, 5]
        lp_loan_data = [
            {"type": "Revolving Loans", "male": 26, "female": 22, "total": 48},
            {"type": "Grants", "male": 10, "female": 8, "total": 18}
        ]
        lp_loan_male_total, lp_loan_female_total = 36, 30
        lp_mkt_male, lp_mkt_female = 10, 8
        lp_service_data = [
            {"service": "Vaccination", "male": 20, "female": 18, "total": 38},
            {"service": "Artificial Insemination", "male": 14, "female": 12, "total": 26},
            {"service": "Advisory Services", "male": 11, "female": 9, "total": 20},
            {"service": "Input Distribution", "male": 7, "female": 5, "total": 12}
        ]
    else:
        lp_trainings = int(lp_df[lp_df["activity"] == "Training"]["count"].sum())
        lp_loans = int(lp_df[lp_df["activity"] == "Loan"]["count"].sum())
        lp_market = int(lp_df[lp_df["activity"] == "Market"]["count"].sum())
        lp_service = 96 # Fallback if not in DB

        lp_train_labels = ["Skills Dev.", "Vocational", "Business Plans"]
        lp_train_male = [int(lp_df[(lp_df["topic"] == t) & (lp_df["gender"] == "Male")]["count"].sum()) for t in lp_train_labels]
        lp_train_female = [int(lp_df[(lp_df["topic"] == t) & (lp_df["gender"] == "Female")]["count"].sum()) for t in lp_train_labels]

        lp_loan_data = []
        for lt in ["Revolving Loans", "Grants"]:
            m = int(lp_df[(lp_df["topic"] == lt) & (lp_df["gender"] == "Male")]["count"].sum())
            f = int(lp_df[(lp_df["topic"] == lt) & (lp_df["gender"] == "Female")]["count"].sum())
            lp_loan_data.append({"type": lt, "male": m, "female": f, "total": m+f})

        lp_loan_male_total = int(lp_df[(lp_df["activity"] == "Loan") & (lp_df["gender"] == "Male")]["count"].sum())
        lp_loan_female_total = int(lp_df[(lp_df["activity"] == "Loan") & (lp_df["gender"] == "Female")]["count"].sum())

        lp_mkt_male = int(lp_df[(lp_df["activity"] == "Market") & (lp_df["gender"] == "Male")]["count"].sum())
        lp_mkt_female = int(lp_df[(lp_df["activity"] == "Market") & (lp_df["gender"] == "Female")]["count"].sum())

        # Fallback for LP service data since it's not in the current table
        lp_service_data = [
            {"service": "Vaccination", "male": 20, "female": 18, "total": 38},
            {"service": "Artificial Insemination", "male": 14, "female": 12, "total": 26},
            {"service": "Advisory Services", "male": 11, "female": 9, "total": 20},
            {"service": "Input Distribution", "male": 7, "female": 5, "total": 12}
        ]

    context = {
        "page_title": "Performance",
        "fsc_trainings": fsc_trainings, "fsc_loans": fsc_loans, "fsc_market": fsc_market, "fsc_phm": fsc_phm,
        "fsc_train_labels": ["Skills Dev.", "Vocational", "Business Plans"], "fsc_train_male": fsc_train_male, "fsc_train_female": fsc_train_female,
        "fsc_loan_data": fsc_loan_data, "fsc_loan_male_total": fsc_loan_male_total, "fsc_loan_female_total": fsc_loan_female_total,
        "fsc_phm_data": fsc_phm_data, "fsc_phm_male_total": fsc_phm_male_total, "fsc_phm_female_total": fsc_phm_female_total,
        "fsc_mkt_male": fsc_mkt_male, "fsc_mkt_female": fsc_mkt_female,

        "lp_trainings": lp_trainings, "lp_loans": lp_loans, "lp_market": lp_market, "lp_service": lp_service,
        "lp_train_labels": ["Skills Dev.", "Vocational", "Business Plans"], "lp_train_male": lp_train_male, "lp_train_female": lp_train_female,
        "lp_loan_data": lp_loan_data, "lp_loan_male_total": lp_loan_male_total, "lp_loan_female_total": lp_loan_female_total,
        "lp_mkt_male": lp_mkt_male, "lp_mkt_female": lp_mkt_female,
        "lp_service_data": lp_service_data,
    }
    return render(request, 'dashboard/performance.html', context)


# ============================================================
# TRAININGS & SKILLS
# ============================================================
@login_required
def trainings(request):
    # KPI Cards
    skills_dev = 32
    vocational = 16
    with_biz_plans = 28
    with_mgmt_skills = 36

    # 1. Training Topics by Gender
    topic_labels = ["GAP", "Climate Res.", "Fin. Literacy", "Book Keeping", "Insurance"]
    topic_male = [64, 50, 44, 38, 34]
    topic_female = [60, 48, 42, 34, 30]

    # 2. Vocational Trades by Gender
    trade_labels = ["Tailoring", "Carpentry", "Painting", "Hair Dressing"]
    trade_male = [10, 7, 5, 4]
    trade_female = [18, 5, 3, 8]

    # 3. Training Sessions (Trend)
    session_labels = ["Mar 2026", "Apr 2026", "May 2026", "Jun 2026"]
    session_male = [20, 25, 28, 32]
    session_female = [18, 22, 26, 30]

    # 4. Business Plan Status
    plan_completed = 28
    plan_pending = 20

    # 5. Skills by Gender
    skill_labels = ["GAP", "CSA", "Fin. Literacy", "Book Keeping"]
    skill_male = [64, 50, 44, 38]
    skill_female = [60, 48, 42, 34]

    # 6. Vocational Training Trend
    trend_labels = ["Q1", "Q2", "Q3"]
    trend_male = [10, 14, 18]
    trend_female = [8, 10, 12]

    context = {
        "page_title": "Trainings & Skills",
        "skills_dev": skills_dev, "vocational": vocational,
        "with_biz_plans": with_biz_plans, "with_mgmt_skills": with_mgmt_skills,

        "topic_labels": topic_labels, "topic_male": topic_male, "topic_female": topic_female,
        "trade_labels": trade_labels, "trade_male": trade_male, "trade_female": trade_female,
        "session_labels": session_labels, "session_male": session_male, "session_female": session_female,
        "plan_completed": plan_completed, "plan_pending": plan_pending,
        "skill_labels": skill_labels, "skill_male": skill_male, "skill_female": skill_female,
        "trend_labels": trend_labels, "trend_male": trend_male, "trend_female": trend_female,
    }
    return render(request, 'dashboard/trainings.html', context)


# ============================================================
# ACCESS TO FINANCE
# ============================================================
@login_required
def finance(request):
    # Fallback data matching the Streamlit design
    total_loans_mobilized = "RWF 45.2M"
    total_grants = "RWF 12.8M"
    fsc_loans = 64
    lp_loans = 48
    loan_male = 60
    loan_female = 52
    
    loan_dist_data = [
        {"type": "Revolving (FSCs)", "male": "12.2M", "female": "10.2M", "total": "22.4M"},
        {"type": "Revolving (LPs)", "male": "10.0M", "female": "8.6M", "total": "18.6M"},
        {"type": "Grants (FSCs)", "male": "4.4M", "female": "3.8M", "total": "8.2M"},
        {"type": "Grants (LPs)", "male": "2.4M", "female": "2.2M", "total": "4.6M"}
    ]
    repayment_data = [
        {"status": "On Track", "count": 92, "male": 50, "female": 42},
        {"status": "Late", "count": 14, "male": 8, "female": 6},
        {"status": "Defaulted", "count": 6, "male": 2, "female": 4}
    ]
    fsc_lp_uptake_male = [34, 26]
    fsc_lp_uptake_female = [30, 22]
    loan_purpose_data = [
        {"purpose": "Input Purchase", "count": 48, "male": 26, "female": 22},
        {"purpose": "Livestock", "count": 32, "male": 18, "female": 14},
        {"purpose": "Equipment", "count": 20, "male": 10, "female": 10},
        {"purpose": "Other", "count": 12, "male": 6, "female": 6}
    ]
    trend_labels = ["Q1", "Q2", "Q3"]
    trend_male = [44, 52, 60]
    trend_female = [36, 44, 52]

    # Formatting for Chart.js
    dist_labels = ["Revolving (FSC)", "Revolving (LP)", "Grants (FSC)", "Grants (LP)"]
    dist_male = [12.2, 10.0, 4.4, 2.4]
    dist_female = [10.2, 8.6, 3.8, 2.2]

    repay_labels = ["On Track", "Late", "Defaulted"]
    repay_male = [50, 8, 2]
    repay_female = [42, 6, 4]

    purpose_labels = ["Input Purchase", "Livestock", "Equipment", "Other"]
    purpose_male = [26, 18, 10, 6]
    purpose_female = [22, 14, 10, 6]

    context = {
        "page_title": "Access to Finance",
        "total_loans_mobilized": total_loans_mobilized,
        "total_grants": total_grants,
        "fsc_loans": fsc_loans,
        "lp_loans": lp_loans,
        "loan_male": loan_male,
        "loan_female": loan_female,
        "loan_dist_data": loan_dist_data,
        "repayment_data": repayment_data,
        "fsc_lp_uptake_male": fsc_lp_uptake_male,
        "fsc_lp_uptake_female": fsc_lp_uptake_female,
        "loan_purpose_data": loan_purpose_data,
        "trend_labels": trend_labels,
        "trend_male": trend_male,
        "trend_female": trend_female,

        # Chart specific data
        "dist_labels": dist_labels, "dist_male": dist_male, "dist_female": dist_female,
        "repay_labels": repay_labels, "repay_male": repay_male, "repay_female": repay_female,
        "purpose_labels": purpose_labels, "purpose_male": purpose_male, "purpose_female": purpose_female,
    }
    return render(request, 'dashboard/finance.html', context)


# ============================================================
# ACCESS TO MARKET
# ============================================================
@login_required
def market(request):
    from database.db_source import load_market
    df = load_market()
    
    if request.user.profile.sector and "sector" in df.columns:
        df = df[df["sector"] == request.user.profile.sector]

    # KPI Fallbacks
    total_revenue = "RWF 34.5M"
    total_contracts = 24
    fsc_linked = 36
    commodity_types = 12
    
    # 1. Sales Chart Data
    sales_labels = ["Beans", "Coffee", "Chili", "Maize"]
    sales_male = [6.8, 5.2, 3.8, 2.7]
    sales_female = [5.6, 4.6, 3.4, 2.4]
    
    # 2. Buyer Chart Data
    buyer_labels = ["Rwanda Grains", "Kigali Fresh", "EA Coffee", "AgroLink"]
    buyer_male = [5, 3, 3, 2]
    buyer_female = [3, 3, 2, 3]
    buyer_data = [
        {"buyer": "Rwanda Grains Co.", "contracts": 8, "male": 5, "female": 3},
        {"buyer": "Kigali Fresh Market", "contracts": 6, "male": 3, "female": 3},
        {"buyer": "East Africa Coffee", "contracts": 5, "male": 3, "female": 2},
        {"buyer": "AgroLink Ltd.", "contracts": 5, "male": 2, "female": 3}
    ]
    
    # 3. Product Agreements Chart Data
    agreement_labels = ["Beans", "Coffee", "Chili", "Livestock", "Vet Prod."]
    agreement_male = [4, 3, 2, 2, 1]
    agreement_female = [3, 2, 2, 1, 1]
    agreement_data = [
        {"product": "Beans", "contracts": 7, "male": 4, "female": 3},
        {"product": "Coffee", "contracts": 5, "male": 3, "female": 2},
        {"product": "Chili", "contracts": 4, "male": 2, "female": 2},
        {"product": "Livestock Prod.", "contracts": 3, "male": 2, "female": 1},
        {"product": "Vet Products", "contracts": 2, "male": 1, "female": 1}
    ]
    
    # 4. Revenue Gender
    revenue_male = 18.4
    revenue_female = 16.1
    
    # 5. Trend Chart Data
    trend_labels = ["Jan", "Feb", "Mar", "Apr"]
    trend_male = [14, 16, 18, 20]
    trend_female = [10, 12, 14, 16]
    
    # 6. Commodity Types Chart Data
    type_labels = ["Agro Inputs", "Beans", "Coffee", "Livestock"]
    type_male = [3, 2, 1, 1]
    type_female = [2, 1, 1, 1]
    commodity_types_data = [
        {"type": "Agro Inputs", "count": 5, "male": 3, "female": 2},
        {"type": "Beans", "count": 3, "male": 2, "female": 1},
        {"type": "Coffee", "count": 2, "male": 1, "female": 1},
        {"type": "Livestock Products", "count": 2, "male": 1, "female": 1}
    ]

    # Use real DB data if available
    if not df.empty:
        try:
            total_revenue = f"RWF {int(df['revenue_rwf'].sum()):,}"
            total_contracts = int(df["contracts"].sum())
        except Exception:
            pass

    context = {
        "page_title": "Access to Market",
        "total_revenue": total_revenue, "total_contracts": total_contracts,
        "fsc_linked": fsc_linked, "commodity_types": commodity_types,
        
        "sales_labels": sales_labels, "sales_male": sales_male, "sales_female": sales_female,
        "buyer_labels": buyer_labels, "buyer_male": buyer_male, "buyer_female": buyer_female, "buyer_data": buyer_data,
        "agreement_labels": agreement_labels, "agreement_male": agreement_male, "agreement_female": agreement_female, "agreement_data": agreement_data,
        "revenue_male": revenue_male, "revenue_female": revenue_female,
        "trend_labels": trend_labels, "trend_male": trend_male, "trend_female": trend_female,
        "type_labels": type_labels, "type_male": type_male, "type_female": type_female, "commodity_types_data": commodity_types_data,
    }
    return render(request, 'dashboard/market.html', context)

# ============================================================
# PHM
# ============================================================
@login_required
def phm(request):
    from database.db_source import load_phm
    df = load_phm()
    if request.user.profile.sector and "sector" in df.columns:
        df = df[df["sector"] == request.user.profile.sector]

    # Fallback Data
    total_materials = 210
    fsc_trained = 86
    storage_facilities = 12
    loss_reduction = "-18%"

    # 1. Materials Chart Data
    mat_labels = ["Storage Bags", "Moisture Meters", "Threshing Machines", "Packaging"]
    mat_male = [42, 12, 7, 48]
    mat_female = [38, 12, 5, 46]

    # 2. Training Sessions Chart Data
    session_labels = ["PHM Practices", "Storage Mgmt", "Packaging"]
    session_male = [12, 10, 8]
    session_female = [10, 8, 8]

    # 3. Loss Reduction Trend Chart Data
    trend_labels = ["Baseline", "Midline", "Current"]
    trend_male = [22, 18, 14]
    trend_female = [20, 16, 12]

    # 4. FSC Trained Gender Chart Data
    trained_male = 44
    trained_female = 42

    # 5. PHM Training Topics Chart Data
    topic_labels = ["Post-Harvest", "Storage Mgmt", "Packaging"]
    topic_male = [20, 14, 10]
    topic_female = [18, 12, 12]

    # 6. PHM Adoption Trend Chart Data
    adoption_labels = ["Jan", "Feb", "Mar"]
    adoption_male = [20, 32, 44]
    adoption_female = [20, 30, 42]

    # If real DB data exists
    if not df.empty:
        try:
            total_materials = int(df["total"].sum())
        except Exception:
            pass

    context = {
        "page_title": "Post-Harvest Handling (PHM)",
        "total_materials": total_materials,
        "fsc_trained": fsc_trained,
        "storage_facilities": storage_facilities,
        "loss_reduction": loss_reduction,

        "mat_labels": mat_labels, "mat_male": mat_male, "mat_female": mat_female,
        "session_labels": session_labels, "session_male": session_male, "session_female": session_female,
        "trend_labels": trend_labels, "trend_male": trend_male, "trend_female": trend_female,
        "trained_male": trained_male, "trained_female": trained_female,
        "topic_labels": topic_labels, "topic_male": topic_male, "topic_female": topic_female,
        "adoption_labels": adoption_labels, "adoption_male": adoption_male, "adoption_female": adoption_female,
    }
    return render(request, 'dashboard/phm.html', context)


# ============================================================
# IMPACT
# ============================================================
@login_required
def impact(request):
    # KPI Cards
    total_jobs = 842
    business_growth = "+23%"
    total_served = "2,150"
    young_farmers = 680
    
    # 1. Job Types by Gender
    job_labels = ["Full-time", "Part-time", "Contractual", "Casual"]
    job_male = [168, 120, 92, 52]
    job_female = [152, 120, 88, 50]

    # 2. Job Categories by Gender
    cat_labels = ["Tree Nursery", "Tree Planting", "Terracing", "Conservation", "Rain Water", "Tailoring"]
    cat_male = [108, 95, 72, 60, 50, 45]
    cat_female = [102, 90, 70, 60, 48, 42]

    # 3. Service Delivery Trend by Gender
    trend_labels = ["Jan", "Feb", "Mar", "Apr"]
    trend_male = [940, 1000, 1040, 1120]
    trend_female = [880, 940, 970, 1030]

    # 4. Business Growth by Gender
    growth_labels = ["Avg Income", "Sales", "Turnover"]
    growth_male = [12, 9.5, 8]
    growth_female = [11, 8.5, 7]

    # 5. Wage Distribution by Gender
    wage_labels = ["Full-time", "Part-time", "Contractual", "Casual"]
    wage_male = [125000, 68000, 47000, 26000]
    wage_female = [115000, 62000, 43000, 24000]

    # 6. Young Farmers Served
    youth_male = 360
    youth_female = 320

    context = {
        "page_title": "Impact",
        "total_jobs": total_jobs, "business_growth": business_growth,
        "total_served": total_served, "young_farmers": young_farmers,

        "job_labels": job_labels, "job_male": job_male, "job_female": job_female,
        "cat_labels": cat_labels, "cat_male": cat_male, "cat_female": cat_female,
        "trend_labels": trend_labels, "trend_male": trend_male, "trend_female": trend_female,
        "growth_labels": growth_labels, "growth_male": growth_male, "growth_female": growth_female,
        "wage_labels": wage_labels, "wage_male": wage_male, "wage_female": wage_female,
        "youth_male": youth_male, "youth_female": youth_female,
    }
    return render(request, 'dashboard/impact.html', context)



# ============================================================
# BUSINESS GROWTH
# ============================================================
@login_required
def income(request):
    # KPI Cards
    avg_income = "RWF 85,000"
    quarterly_turnover = "RWF 2.4M"
    service_commissions = "RWF 12,000"
    income_growth = "+23%"

    # 1. Monthly Income Trend by Gender
    inc_labels = ["Jan", "Feb", "Mar", "Apr"]
    inc_male = [68, 72, 78, 85]
    inc_female = [60, 64, 70, 76]

    # 2. Income Sources by Gender
    source_labels = ["Crop Sales", "Livestock Sales", "Service Commissions"]
    source_male = [28, 11, 7]
    source_female = [24, 10, 5]

    # 3. Turnover by Quarter
    turnover_labels = ["Q1 2026", "Q2 2026", "Q3 2025"]
    turnover_male = [1.1, 1.3, 1.0]
    turnover_female = [1.0, 1.1, 0.9]

    # 4. Income Growth by Gender
    growth_male = 25
    growth_female = 21

    # 5. Service Commission Types
    commission_labels = ["Vaccination", "Artificial Insemination", "Advisory"]
    commission_male = [3, 2.5, 1.5]
    commission_female = [2, 1.5, 1.5]

    # 6. Quarterly Income Trend
    q_trend_labels = ["Q3 2025", "Q1 2026", "Q2 2026"]
    q_trend_male = [10, 11.5, 13]
    q_trend_female = [9, 10.5, 11.5]

    context = {
        "page_title": "Business Growth",
        "avg_income": avg_income, "quarterly_turnover": quarterly_turnover,
        "service_commissions": service_commissions, "income_growth": income_growth,

        "inc_labels": inc_labels, "inc_male": inc_male, "inc_female": inc_female,
        "source_labels": source_labels, "source_male": source_male, "source_female": source_female,
        "turnover_labels": turnover_labels, "turnover_male": turnover_male, "turnover_female": turnover_female,
        "growth_male": growth_male, "growth_female": growth_female,
        "commission_labels": commission_labels, "commission_male": commission_male, "commission_female": commission_female,
        "q_trend_labels": q_trend_labels, "q_trend_male": q_trend_male, "q_trend_female": q_trend_female,
    }
    return render(request, 'dashboard/income.html', context)


# ============================================================
# GREEN JOBS
# ============================================================
@login_required
def jobs(request):
    # KPI Cards
    total_jobs = 842
    full_time = 320
    part_time = 240
    contract_casual = 282

    # 1. Average Wages by Gender
    wage_labels = ["Full-time", "Part-time", "Contractual", "Casual"]
    wage_male = [125000, 68000, 47000, 26000]
    wage_female = [115000, 62000, 43000, 24000]

    # 2. Job Categories by Gender
    cat_labels = ["Tree Nursery", "Tree Planting", "Terracing", "Conservation", "Rain Water", "Tailoring"]
    cat_male = [108, 95, 72, 60, 50, 45]
    cat_female = [102, 90, 70, 60, 48, 42]

    # 3. Job Security by Gender
    security_labels = ["Permanent", "Temporary", "Seasonal"]
    security_male = [168, 216, 46]
    security_female = [152, 204, 56]

    # 4. Job Types by Gender
    type_labels = ["Full-time", "Part-time", "Contractual"]
    type_male = [168, 120, 142]
    type_female = [152, 120, 140]

    # 5. Green Jobs by Gender
    jobs_male = 430
    jobs_female = 412

    # 6. Job Creation Trend
    trend_labels = ["Jan", "Feb", "Mar", "Apr"]
    trend_male = [90, 120, 160, 430]
    trend_female = [90, 120, 160, 412]

    context = {
        "page_title": "Green Jobs",
        "total_jobs": total_jobs, "full_time": full_time, "part_time": part_time, "contract_casual": contract_casual,

        "wage_labels": wage_labels, "wage_male": wage_male, "wage_female": wage_female,
        "cat_labels": cat_labels, "cat_male": cat_male, "cat_female": cat_female,
        "security_labels": security_labels, "security_male": security_male, "security_female": security_female,
        "type_labels": type_labels, "type_male": type_male, "type_female": type_female,
        "jobs_male": jobs_male, "jobs_female": jobs_female,
        "trend_labels": trend_labels, "trend_male": trend_male, "trend_female": trend_female,
    }
    return render(request, 'dashboard/jobs.html', context)



# ============================================================
# SERVICE DELIVERY
# ============================================================
@login_required
def services(request):
    # KPI Cards
    total_served = "2,150"
    young_farmers = 680
    service_growth = "+18%"
    sectors_covered = 2

    # 1. Farmers Served Over Time by Gender
    time_labels = ["Jan", "Feb", "Mar", "Apr"]
    time_male = [940, 1000, 1040, 1120]
    time_female = [880, 940, 970, 1030]

    # 2. Service Types by Gender
    type_labels = ["Vaccination", "Artificial Insemination", "Advisory Services", "Input Distribution"]
    type_male = [350, 220, 290, 260]
    type_female = [330, 200, 270, 230]

    # 3. Young Farmers Served
    young_male = 360
    young_female = 320

    # 4. Service Growth by Gender
    growth_labels = ["Vaccination", "Advisory", "Inputs"]
    growth_male = [18, 15, 12]
    growth_female = [17, 14, 11]

    # 5. Farmers Served by Sector
    sector_labels = ["Gitoki", "Kabarore"]
    sector_male = [650, 470]
    sector_female = [600, 430]

    # 6. Service Reach by Age Group
    age_labels = ["18–25", "26–35", "36–45", "46–55", "56+"]
    age_male = [170, 190, 320, 270, 170]
    age_female = [150, 170, 300, 250, 160]

    context = {
        "page_title": "Service Delivery",
        "total_served": total_served, "young_farmers": young_farmers,
        "service_growth": service_growth, "sectors_covered": sectors_covered,

        "time_labels": time_labels, "time_male": time_male, "time_female": time_female,
        "type_labels": type_labels, "type_male": type_male, "type_female": type_female,
        "young_male": young_male, "young_female": young_female,
        "growth_labels": growth_labels, "growth_male": growth_male, "growth_female": growth_female,
        "sector_labels": sector_labels, "sector_male": sector_male, "sector_female": sector_female,
        "age_labels": age_labels, "age_male": age_male, "age_female": age_female,
    }
    return render(request, 'dashboard/services.html', context)


# ============================================================
# VOCATIONAL TRAINING
# ============================================================
@login_required
def vocational(request):
    # KPI Cards
    total_trained = 48
    certificates = 42
    business_plans = 28
    employment_rate = "78%"

    # 1. Training Completion by Gender
    comp_labels = ["Completed", "Pending"]
    comp_male = [22, 4]
    comp_female = [20, 2]

    # 2. Vocational Trades by Gender
    trade_labels = ["Tailoring", "Carpentry", "Painting", "Hair Dressing"]
    trade_male = [10, 7, 5, 4]
    trade_female = [18, 5, 3, 8]

    # 3. Employment Outcome
    outcome_labels = ["Employed", "Self-Employed", "Seeking"]
    outcome_male = [15, 8, 3]
    outcome_female = [12, 7, 3]

    # 4. Business Plans Created
    plan_labels = ["With Plan", "Without Plan"]
    plan_male = [14, 12]
    plan_female = [14, 8]

    # 5. Trades Trend (Quarterly)
    trend_labels = ["Q1", "Q2", "Q3"]
    trend_male = [10, 14, 18]
    trend_female = [8, 10, 12]

    # 6. Tracer Study (6 Months Post-Training)
    tracer_labels = ["Income Increased", "Income Same", "No Income"]
    tracer_male = [25, 5, 2]
    tracer_female = [22, 4, 2]

    context = {
        "page_title": "Vocational Training",
        "total_trained": total_trained, "certificates": certificates,
        "business_plans": business_plans, "employment_rate": employment_rate,

        "comp_labels": comp_labels, "comp_male": comp_male, "comp_female": comp_female,
        "trade_labels": trade_labels, "trade_male": trade_male, "trade_female": trade_female,
        "outcome_labels": outcome_labels, "outcome_male": outcome_male, "outcome_female": outcome_female,
        "plan_labels": plan_labels, "plan_male": plan_male, "plan_female": plan_female,
        "trend_labels": trend_labels, "trend_male": trend_male, "trend_female": trend_female,
        "tracer_labels": tracer_labels, "tracer_male": tracer_male, "tracer_female": tracer_female,
    }
    return render(request, 'dashboard/vocational.html', context)


from reports.builder import available_datasets, available_filters, build, summary_kpis, report_metadata
from reports.exporters import to_csv, to_excel, to_pdf
from django.http import HttpResponse
import zipfile
import io

@login_required
def reports_view(request):
    all_datasets = available_datasets()
    user_role = request.user.profile.role
    
    if user_role == "pm":
        allowed_datasets = ["Project Participants", "Performance (FSC)", "Performance (Livelihood Participants)", "Green Jobs"]
        datasets_list = [d for d in all_datasets if d in allowed_datasets]
    else:
        datasets_list = all_datasets

    filters = available_filters()
    preview_data = {}
    kpis = {}
    selected_datasets = []
    
    if request.method == "POST":
        action = request.POST.get("action")
        selected_datasets = request.POST.getlist("datasets")
        
        # 1. Preview Mode (No download)
        if action == "preview":
            report = build(selected_datasets, {})
            kpis = summary_kpis(report)
            # We only preview the first 5 rows of each dataset to keep the page fast
            preview_data = {name: df.head(5).to_dict(orient="records") for name, df in report.items()}
            
        # 2. Download Mode
        elif action == "download":
            fmt = request.POST.get("format")
            report = build(selected_datasets, {}) 
            kpis = summary_kpis(report)
            meta = report_metadata(request.user.username, {})

            if fmt == "CSV":
                if len(report) == 1:
                    name, df = next(iter(report.items()))
                    response = HttpResponse(content_type='text/csv')
                    response['Content-Disposition'] = f'attachment; filename="{name}.csv"'
                    response.write(to_csv(df))
                    return response
                else:
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as z:
                        for name, df in report.items():
                            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
                            z.writestr(f"{safe_name}.csv", df.to_csv(index=False))
                    response = HttpResponse(zip_buffer.getvalue(), content_type='application/zip')
                    response['Content-Disposition'] = 'attachment; filename="crcsp_report.zip"'
                    return response

            elif fmt == "Excel":
                response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                response['Content-Disposition'] = 'attachment; filename="crcsp_report.xlsx"'
                response.write(to_excel(report, kpis, meta))
                return response
                
            elif fmt == "PDF":
                response = HttpResponse(content_type='application/pdf')
                response['Content-Disposition'] = 'attachment; filename="crcsp_report.pdf"'
                response.write(to_pdf(report, kpis, meta))
                return response

    return render(request, 'dashboard/reports.html', {
        'page_title': 'Dynamic Reports',
        'datasets': datasets_list,
        'filters': filters,
        'user_role': user_role,
        'preview_data': preview_data,
        'kpis': kpis,
        'selected_datasets': selected_datasets,
    })
