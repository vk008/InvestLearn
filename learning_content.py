
# learning_content.py

COURSES = {
    "investment_basics": {
        "title": "Investment Basics",
        "description": "Understand investing, returns, compounding and saving.",
        "lessons": [
            {
                "heading": "1. Introduction to Investing",
                "content": """
Investing means putting money into financial assets with the
expectation of earning returns over time. Common investment
instruments include shares, bonds, mutual funds and deposits.

Saving generally focuses on preserving money and maintaining
liquidity. Investing focuses on growing wealth, although investment
values can rise or fall.

An investor should consider their financial goals, time horizon,
liquidity requirements and risk tolerance before investing.
"""
            },
            {
                "heading": "2. Understanding Investment Returns",
                "content": """
Investment return measures the gain or loss from an investment.
It can include income such as dividends and changes in the market
value of an asset.

Simple return can be calculated as:

Return (%) = (Ending Value - Initial Investment)
             / Initial Investment × 100

For example, if an investment of ₹10,000 grows to ₹11,000,
the gain is ₹1,000 and the return is 10%.

Returns can be positive or negative. A past return does not
guarantee a future return.
"""
            },
            {
                "heading": "3. Power of Compounding",
                "content": """
Compounding means earning returns on both the original investment
and previously accumulated returns.

The future value formula is:

FV = P × (1 + r)^n

P is the initial investment, r is the periodic rate of return
and n is the number of periods.

For example, ₹10,000 invested at an assumed annual return of 10%
becomes ₹11,000 after one year. In the second year, the return
is calculated on ₹11,000 rather than only ₹10,000.

Compounding becomes more powerful over longer periods.
The assumed rate is not a guaranteed investment return.
"""
            }
        ]
    },

    "risk_return": {
        "title": "Risk and Return",
        "description": "Understand investment risk, volatility and expected return.",
        "lessons": [
            {
                "heading": "1. Meaning of Investment Risk",
                "content": """
Investment risk is the possibility that actual returns may differ
from expected returns. An investor may earn less than expected
or lose part of the invested capital.

Equity prices can change because of company performance,
economic conditions, interest rates, competition and investor
sentiment.

Higher uncertainty generally requires investors to expect
compensation through a higher expected return. It does not
guarantee that a higher return will actually occur.
"""
            },
            {
                "heading": "2. Types of Risk",
                "content": """
Systematic risk affects the broader market. Examples include
economic recessions, inflation, interest-rate changes and
geopolitical events. Diversification cannot eliminate this risk.

Unsystematic risk is specific to a company or industry.
Examples include management failure, product recalls and
company-specific financial problems.

Diversification can reduce unsystematic risk by spreading
investments across different companies and sectors.
"""
            },
            {
                "heading": "3. Volatility and Risk Tolerance",
                "content": """
Volatility describes how much an asset's price or returns
fluctuate over time. Standard deviation is commonly used
to measure the variability of returns.

Risk tolerance is an investor's ability and willingness
to accept uncertainty and possible losses.

An investor's time horizon, income stability, financial goals
and ability to absorb losses can influence risk tolerance.

Volatility is one measure of risk, but it does not capture
every possible investment risk.
"""
            }
        ]
    },

    "diversification": {
        "title": "Portfolio Diversification",
        "description": "Learn how diversification helps manage concentration risk.",
        "lessons": [
            {
                "heading": "1. Meaning of Diversification",
                "content": """
Diversification means spreading investments across different
companies, industries or asset classes rather than investing
all available money in a single asset.

The purpose is to reduce the impact of poor performance
in one investment on the overall portfolio.

For example, holding shares from banking, information technology
and consumer goods companies may reduce dependence on one sector.
"""
            },
            {
                "heading": "2. Asset Allocation",
                "content": """
Asset allocation is the process of deciding how much money
to invest in different asset classes, such as equities,
bonds and cash.

The allocation depends on investment objectives, risk tolerance
and time horizon.

A portfolio heavily concentrated in one stock or sector
can experience larger losses if that stock or sector performs
poorly.
"""
            },
            {
                "heading": "3. Correlation and Portfolio Risk",
                "content": """
Correlation measures how two investments move in relation
to each other.

A positive correlation means investments tend to move
in the same direction. A negative correlation means they
tend to move in opposite directions.

Combining investments with lower correlation can help
reduce overall portfolio volatility.

Diversification reduces some risks but does not guarantee
profits or prevent losses during broad market declines.
"""
            }
        ]
    },

    "equity_markets": {
        "title": "Equity Markets",
        "description": "Understand shares, stock exchanges and market indices.",
        "lessons": [
            {
                "heading": "1. What Are Shares?",
                "content": """
A share represents a unit of ownership in a company.
An investor who purchases equity shares becomes a shareholder.

Shareholders may benefit from price appreciation and dividends,
but share prices can also fall and dividends are not guaranteed.

Equity investments involve market and company-specific risks.
"""
            },
            {
                "heading": "2. Stock Exchanges in India",
                "content": """
The National Stock Exchange (NSE) and Bombay Stock Exchange
(BSE) are major stock exchanges in India.

Stock exchanges provide an organised platform for buying
and selling listed securities.

Investors generally place orders through registered brokers.
Demat accounts are used to hold securities in electronic form.
"""
            },
            {
                "heading": "3. Market Indices",
                "content": """
A market index tracks the performance of a selected group
of securities.

The NIFTY 50 tracks 50 major companies listed on the NSE,
subject to the index methodology.

The BSE SENSEX tracks 30 major companies listed on the BSE.

Indices are commonly used as market benchmarks to understand
broad market performance. An index is not the same as an
individual stock or a guaranteed investment return.
"""
            }
        ]
    },

    "behavioral_finance": {
        "title": "Behavioral Finance",
        "description": "Understand psychological biases affecting investment decisions.",
        "lessons": [
            {
                "heading": "1. Introduction to Behavioral Finance",
                "content": """
Behavioral finance studies how psychological factors influence
financial decisions.

Traditional financial models often assume rational decision-making.
In practice, investors may be influenced by emotions, habits,
social pressure and cognitive biases.

Recognising these biases can help investors make more disciplined
decisions.
"""
            },
            {
                "heading": "2. Overconfidence and Herd Behaviour",
                "content": """
Overconfidence occurs when investors overestimate their knowledge
or ability to predict market movements.

It may lead to excessive trading, concentrated portfolios
or ignoring investment risks.

Herd behaviour occurs when investors follow the actions
of other people rather than independently evaluating
information.

Buying a stock only because many others are buying it
is an example of herd behaviour.
"""
            },
            {
                "heading": "3. Loss Aversion and Panic Selling",
                "content": """
Loss aversion describes the tendency to experience the pain
of a loss more strongly than the pleasure of an equivalent gain.

It may cause investors to hold losing investments for too long
or sell investments in panic during market declines.

A disciplined investor should evaluate the original investment
reason, available information, financial goals and risk limits
rather than making decisions only because of fear.
"""
            }
        ]
    }
}
