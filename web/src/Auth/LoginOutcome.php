<?php

declare(strict_types=1);

namespace cSolaR\Auth;

enum LoginOutcome
{
    case Success;
    case Wrong;
    case Blocked;
}
